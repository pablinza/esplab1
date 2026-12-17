import machine, time
led1 = machine.Pin(13, machine.Pin.OUT)	#Salida GPIO13
led2 = machine.Pin(14, machine.Pin.OUT)	#Salida GPIO14
but1 = machine.Pin(25, machine.Pin.IN, machine.Pin.PULL_UP) #Entrada GPIO25 con Pull-up
cnt1 = cnt2 = cnt3 = 0 #Inicializa contadores
BUT_OPEN = 0	#Define el primer estado como LED_OFF
BUT_CLOSE  = 1	#Define el primer estado como LED_ON
state  = BUT_OPEN #Estado inicial de la FSM
        
def loop():		#Bucle principal con periodo de 1ms activado por tickms 
    tarea1()	#Primera tarea
    tarea2()	#Segunda tarea
    tarea3()	#Tercera tarea
    
def tarea1(): #Destello led1 1Hz a 20% del ciclo activo
    global cnt1
    cnt1 += 1
    if cnt1 > 999: #100%
        cnt1 = 0
        led1.on()
    if cnt1 == 200:#20%
        led1.off()

def tarea2(): #Destello led2 4Hz a 20% del ciclo activo
    global cnt2
    cnt2 += 1
    if cnt2 > 249: #100%
        cnt2 = 0
        led2.on()
    if cnt2 == 50: #20% 
        led2.off()
        
def tarea3(): #Lectura del pulsador but1 para control de salida
    global cnt3, state
    value = but1.value() #Lectura del pulsador
    if state == BUT_OPEN: #Pulsador Abierto
        if value == 0: #Si pulsador esta presionado
            cnt3 += 1
            if cnt3 > 200: #Tiempo requerido 200ms
                cnt3 = 0
                print("PRESIONADO\r\n")
                state = BUT_CLOSE
        else:
            cnt3 = 0
    elif state == BUT_CLOSE: #Pulsador Cerrado
        if value == 1: #Si pulsador esta liberado
            cnt3 += 1;
            if cnt3 > 200: #Tiempo requerido 200ms
                cnt3 = 0
                state = BUT_OPEN
        else:
            cnt3 = 0

timeold = time.ticks_ms() #lectura del contador de tiempo inicial
while True: #Bucle principal para control de llamadas concurrentes. 
    timenow = time.ticks_ms() #Inicia el contador tiempo en ms
    if time.ticks_diff(timenow, timeold) >= 0: #Base de tiempo para 1ms
        timeold = time.ticks_add(timeold, 1) #Actualiza la variable contador de tiempo
        loop()
