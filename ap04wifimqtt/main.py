import machine, time, network
from umqtt.simple import MQTTClient
led1 = machine.Pin(13, machine.Pin.OUT)	#Salida GPIO13
led2 = machine.Pin(14, machine.Pin.OUT)	#Salida GPIO14
led3 = machine.Pin(27, machine.Pin.OUT)	#Salida GPIO27
but1 = machine.Pin(32, machine.Pin.IN, machine.Pin.PULL_UP) #Entrada But1
but2 = machine.Pin(33, machine.Pin.IN, machine.Pin.PULL_UP) #Entrada But2
#tickms = machine.Timer(0)	#Configura el Temporizador 0
#tickms.init(period=1, mode=machine.Timer.PERIODIC, callback=lambda t:loop())
net = network.WLAN(network.STA_IF) #Crea la interfaz Wi-Fi en modo estacion
net.active(True) #Activa la intefaz (antena de red)
NET_INIT = 0 
NET_CONN = 1
NET_READY = 2
NET_DISC = 3
IOT_INIT = 0
IOT_READY = 1
IOT_DISC = 2
iot_sta = net_sta = but1_sta = but2_sta = 0 #Variables de estado MEF
client = None #Variable cliente para la clase MQTT
cnt1 = cnt2 = cnt3 = cnt4 = cnt5 = 0 #Inicializa contadores
but2val = 0 #Estado del pulsador 2
def loop():		#Bucle principal con periodo de 1ms activado por tickms 
    tarea1()	#Destellar LED
    tarea2()	#Establece la conexion a RED
    tarea3()	#Lectura de pulsador but1 momentaneo(no-latch)
    tarea4()	#Lectura de pulsador but2 enclavado(latch)
    tarea5()	#Establece la conectividad MQTT para enviar y recibir
    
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

def tarea3(): #Lectura del pulsador but1
    global cnt3, but1_sta
    value = but1.value() #Lectura del pulsador
    if but1_sta == 0: #Pulsador Abierto
        if value == 0: #Si pulsador esta presionado
            cnt3 += 1
            if cnt3 > 200: #Tiempo requerido 200ms (debounce)
                cnt3 = 0
                sendMQTT("/esp32/but1", 1) #Envia valor but1=1
                but1_sta = 1
        else: cnt3 = 0
    elif but1_sta == 1: #Pulsador Cerrado
        if value == 1: #Si pulsador esta liberado
            cnt3 += 1;
            if cnt3 > 200: #Tiempo requerido 200ms
                cnt3 = 0
                sendMQTT("/esp32/but1", 0) #Envia balor but1=0
                but1_sta = 0
        else: cnt3 = 0
            
def tarea4(): #Lectura del pulsador but2
    global cnt4, but2_sta, but2val
    value = but2.value() #Lectura del pulsador
    if but2_sta == 0: #Pulsador Abierto
        if value == 0: #Si pulsador esta presionado
            cnt4 += 1
            if cnt4 > 200: #Tiempo requerido 200ms (debounce)
                cnt4 = 0
                if but2val == 0: but2val = 1
                else: but2val = 0
                sendMQTT("/esp32/but2", but2val) #Envia valor but2
                but2_sta = 1
        else: cnt4 = 0
    elif but2_sta == 1: #Pulsador Cerrado
        if value == 1: #Si pulsador esta liberado
            cnt4 += 1;
            if cnt4 > 200: #Tiempo requerido 200ms
                cnt4 = 0
                but2_sta = 0
        else: cnt4 = 0

def tarea5(): #Establece conectividad MQTT Send/Recv
    global cnt5, iot_sta, client
    if iot_sta == IOT_INIT: #Inicia la conexion al broker y suscripcion
        if net_sta == NET_READY:
            client = MQTTClient("udev1", "192.168.0.106", port=1883)
            client.set_callback(recvMQTT) #Define el callback de escucha
            try:
                client.connect() #Conecta al broker MQTT
                client.subscribe(b"/esp32/led3") #Suscribe al topico
                cnt5 = 0
                iot_sta = IOT_READY
            except OSError as e:
                print("Error al publicar:", e)
                iot_sta = IOT_DISC
    elif iot_sta == IOT_READY: #Verifica mensajes cada 100ms
        cnt5 = cnt5 + 1
        if cnt5 > 99:
            try:
                client.check_msg()
            except OSError as e:
                print("Error MQTT:", e)
                client.close()
                iot_sta == IOT_DISC
            cnt5 = 0
    elif iot_sta == IOT_DISC: #Tiempo de espera para reconectar MQTT
        cnt5 = cnt5 + 1
        if cnt5 > 9999:
                cnt5 = 0
                iot_sta == IOT_INIT
                
def sendMQTT(topic, valor): #Enviar mensaje mqtt
    global client
    if iot_sta == IOT_READY:
        print(">%s=%d" %(topic,valor)) #Muestra mensaje enviado
        try: client.publish(topic.encode("utf-8"), str(valor).encode("utf-8"))#Publica
        except Exception as e: print("Error:", e)

# Función callback que se ejecuta al recibir un mensaje mqtt
def recvMQTT(topic, msg):
    print("<%s=%s" %(topic.decode(), msg.decode())) #Muestra mensaje recibido
    value = int(msg.decode("utf-8")) #Decodifica el mensaje a numero entero
    if value == 0: led3.off()
    if value == 1: led3.on()
    
timeold = time.ticks_ms() #lectura del contador de tiempo inicial
while True: #Bucle principal para control de llamadas concurrentes. 
    timenow = time.ticks_ms() #Inicia el contador tiempo en ms
    if time.ticks_diff(timenow, timeold) >= 0: #Base de tiempo para 1ms
        timeold = time.ticks_add(timeold, 1) #Actualiza la variable contador de tiempo
        loop()
