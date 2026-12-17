import machine, time, dht, network, esp32, usocket
led1 = machine.Pin(13, machine.Pin.OUT)	#Salida GPIO13
led2 = machine.Pin(14, machine.Pin.OUT)	#Salida GPIO14
sen1 = dht.DHT11(machine.Pin(32)) #Entrada del sensor requiere pull-up 10k
#tickms = machine.Timer(0)	#Configura el Temporizador 0
#tickms.init(period=1, mode=machine.Timer.PERIODIC, callback=lambda t:loop())
net = network.WLAN(network.STA_IF) #Crea la interfaz Wi-Fi en modo estacion
net.active(True) #Activa la intefaz (antena de red)
NET_INIT = 0 
NET_CONN = 1
NET_READY = 2
NET_DISC = 3
net_sta = udp_sta = 0 #Variables de estado MEF
cnt1 = cnt2 = cnt3 = cnt4 = 0 #Inicializa contadores
tval = hval = 0 #Datos de medicion
def loop():		#Bucle principal con periodo de 1ms activado por tickms 
    tarea1()	#Destellar LED
    tarea2()	#Establece la conexion a RED
    tarea3()	#Captura y Envia Mensaje
    tarea4()	#Enviar mensaje UDP cada 5 segundos
    
def tarea1(): #Destello led1 1Hz a 20% del ciclo activo
    global cnt1
    cnt1 += 1
    if cnt1 > 999: #100%
        cnt1 = 0
        led1.on()
    if cnt1 == 200:#20%
        led1.off()

def tarea2(): #Controla la conexion a la red WIFI
    global net_sta, cnt2, net
    if net_sta == NET_INIT:#Estado para conectar a la red Wi-Fi
        if not net.isconnected():
            net.connect("BLINZAR", "defkor98") #Conecta a la red Wi-Fi
        net_sta = NET_CONN
    elif net_sta == NET_CONN: #Estado para confirmar Conexion Wi-Fi
        if net.isconnected(): #Verifica si esta conectado 
            print("config:", net.ipconfig("addr4"))
            led2.on() #Activar led2 
            net_sta = NET_READY
    elif net_sta == NET_READY: #Estado para Verificar conexion Wi-Fi
        if net.status() != network.STAT_GOT_IP:
            led2.off() #Apagar led2
            net.disconnect()
            net_sta = NET_DISC
    elif net_sta == NET_DISC: #Estado de espera 5 seg por perdida Wi-Fi
            cnt2 = cnt2 + 1
            if cnt2 > 4999:
                cnt2 = 0
                net_sta == NET_INIT

def tarea3(): #Lectura del sensor cada 2 segundos
    global cnt3, tval, hval
    cnt3 += 1
    if cnt3 == 1000: #Medicion al 1er segundo
        sen1.measure() 
    if cnt3 >= 2000: #Lectura al 2do segundo
        tval = sen1.temperature()
        hval = sen1.humidity()
        cnt3 = 0
        
def tarea4(): #Enviar mensaje UDP cada 5 segundos
    global cnt4, udp_sta
    cnt4 += 1
    if net_sta == NET_READY: #Si la conexion fue establecida
        if udp_sta == 0: #Estado para enviar dato UDP
            try:
                s = usocket.socket(usocket.AF_INET, usocket.SOCK_DGRAM) #Configura el socket UDP
                s.setsockopt(usocket.SOL_SOCKET, usocket.SO_BROADCAST, 1)#Envío de paquetes broadcast
                message = "T:%dC H:%d%% Internal:%d" %(tval, hval,esp32.raw_temperature())
                bytes_to_send = message.encode("utf-8") #Codifica el mensaje con los datos 
                s.sendto(bytes_to_send, ('255.255.255.255', 1234)) #Envia mensaje UDP por puerto 1234
                s.close() #Cierra el puerto
                print("UDP Enviado\r\n")
            except:
                print("Sin conexion a la red")
            udp_sta = 1
        elif udp_sta == 1: #Estado de espera para el reenvio de datos
            if cnt4 > 4999: #Espera de 5 segundos
                cnt4 = 0
                udp_sta = 0
    
timeold = time.ticks_ms() #lectura del contador de tiempo inicial
while True: #Bucle principal para control de llamadas concurrentes. 
    timenow = time.ticks_ms() #Inicia el contador tiempo en ms
    if time.ticks_diff(timenow, timeold) >= 0: #Base de tiempo para 1ms
        timeold = time.ticks_add(timeold, 1) #Actualiza la variable contador de tiempo
        loop()   
    
