from machine import Pin, Timer, PWM, ADC
tickms = Timer(0)
tickms.init(period=1, mode=Timer.PERIODIC, callback=lambda t:loop())
led1 = Pin(13, Pin.OUT)					#Salida GPIO13
led2 = PWM(Pin(12),freq=500,duty=1023)	#Salida PWM GPIO12
led3 = PWM(Pin(14),freq=500,duty=1023)	#Salida PWM GPIO14
but1 = Pin(25, Pin.IN, Pin.PULL_UP) 	#Entrada GPIO25 con Pull-up
butok = 0 #Variable de indicacion (Bandera) de evento 
def Event1(pin): #Servicio de interrupcion en el pulsador
     global butok
     butok = 1	#Activa bandera del evento
but1.irq(trigger=Pin.IRQ_FALLING, handler=Event1) #Interrupcion externa

adc1 = ADC(Pin(32),atten=ADC.ATTN_11DB) #Configura entrada CH4 del ADC1
adc1.width(10)	#Resolucion 10-bit con entrada atenuada a 11db (28% VDD) 
adc2 = ADC(Pin(33),atten=ADC.ATTN_11DB) #Configura entrada CH4 del ADC1
adc2.width(10)
cnt1 = cnt2 = 0 		#Inicializa contadores
adcval1 = adcval2 = 0	#Variables para resultados ADC
AD_READ1 = 0	#Primer estado lectura CH4
AD_READ2  = 1	#Segundo estado lectura CH5
AD_PWM = 2		#Tercer estdo para control PWM
AD_WAIT	= 3		#Cuarto estado de espera
state  = AD_WAIT #Estado inicial de la FSM

def loop():		#Bucle principal con periodo de 1ms activado por tickms 
    tarea1()	#Primera tarea
    tarea2()	#Lectura ADC y control PWM
    tarea3()	#Atencion evento but1
        
def tarea1(): #Destello led1 1Hz a 20% del ciclo activo
    global cnt1
    cnt1 += 1
    if cnt1 > 999:
        cnt1 = 0
        led1.on()
    if cnt1 == 200:
        led1.off()


def tarea2():  #Lectura ADC canal 4 y 5
    global cnt2, state, adcval1, adcval2
    cnt2 += 1
    if state == AD_READ1:#Lectura CH4
        adcval1 = adc1.read()
        state = AD_READ2    
    elif state == AD_READ2:#Lectura CH5
        adcval2 = adc2.read()
        state = AD_PWM
    elif state == AD_PWM: #Control PWM
        led2.duty(adcval1); 
        led3.duty(adcval2);
        state = AD_WAIT
    elif state == AD_WAIT: #Espera entre lectura
        if cnt2 >= 249:
            cnt2 = 0
            state = AD_READ1

def tarea3():#Atencion a la bandera del evento
    global butok
    if butok > 0:
        butok = 0
        print(f"Presionado")

    