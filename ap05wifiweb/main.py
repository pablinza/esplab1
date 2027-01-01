import machine, time, network, usocket, gc
led1 = machine.Pin(13, machine.Pin.OUT)	#Salida GPIO13
led2 = machine.Pin(14, machine.Pin.OUT)	#Salida GPIO14
led3 = machine.Pin(27, machine.Pin.OUT)	#Salida GPIO27
but1 = machine.Pin(32, machine.Pin.IN, machine.Pin.PULL_UP) #Entrada But1
but2 = machine.Pin(33, machine.Pin.IN, machine.Pin.PULL_UP) #Entrada But2
net = network.WLAN(network.STA_IF) #Crea la interfaz Wi-Fi en modo estacion
net.active(True) #Activa la intefaz (antena de red)
NET_INIT, NET_CONN, NET_READY, NET_DISC = 0, 1, 2, 3 #Definicion de estados NET
WEB_INIT, WEB_LISTEN, WEB_REQUEST, WEB_WAIT = 0, 1, 2, 3 #Definicion de estados WEB
web_sta = net_sta = but1_sta = but2_sta = 0 #Variables de estado MEF
cnt1 = cnt2 = cnt3 = cnt4 = cnt5 = 0 #Inicializa contadores
but1val = but2val = 0 #Estado del pulsador 1 y 2
s = conn = addr = None #Variables globales de conexion
def loop():		#procedimiento principal con periodo de 1ms 
    tarea1()	#Destellar LED
    tarea2()	#Establece la conexion a RED
    tarea3()	#Lectura de pulsador but1 (latch)
    tarea4()	#Lectura de pulsador but2 (latch)
    tarea5()	#Servidor WEB para atender clientes HTTP 
    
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
            net.connect("MIWIFI", "mipass") #Conecta a la red Wi-Fi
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
                net_sta = NET_INIT

def tarea3(): #Lectura del pulsador but1
    global cnt3, but1_sta, but1val
    value = but1.value() #Lectura del pulsador
    if but1_sta == 0: #Pulsador Abierto
        if value == 0: #Si pulsador esta presionado
            cnt3 += 1
            if cnt3 > 200: #Tiempo requerido 200ms (debounce)
                cnt3 = 0
                if but1val == 0: but1val = 1
                else: but1val = 0
                but1_sta = 1
        else: cnt3 = 0
    elif but1_sta == 1: #Pulsador Cerrado
        if value == 1: #Si pulsador esta liberado
            cnt3 += 1;
            if cnt3 > 200: #Tiempo requerido 200ms
                cnt3 = 0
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
                but2_sta = 1
        else: cnt4 = 0
    elif but2_sta == 1: #Pulsador Cerrado
        if value == 1: #Si pulsador esta liberado
            cnt4 += 1;
            if cnt4 > 200: #Tiempo requerido 200ms
                cnt4 = 0
                but2_sta = 0
        else: cnt4 = 0

def tarea5(): #Atencion de solicitud WEB
    global cnt5, web_sta, s, conn, addr
    if web_sta == WEB_INIT: #Inicia la conexion HTTP del servidor
        if net_sta == NET_READY:
            try:
                s = usocket.socket(usocket.AF_INET, usocket.SOCK_STREAM) #Configura el socket TCP
                s.setsockopt(usocket.SOL_SOCKET, usocket.SO_REUSEADDR, 1) #Reutilizar el puerto 
                s.bind(('', 80)) #Puerto de escucha 80 = HTTP
                s.listen(5) #Define un maximo de conexiones entrantes
                s.setblocking(False) #Configura la escucha como proceso no bloqueante
                cnt5 = 0
                web_sta = WEB_LISTEN #Pasa a estado listo si no hay error de socket
            except OSError as e: 
                print("Error web_init:", e)
                web_sta = WEB_WAIT #Pasa a estado de espera para reintentar en caso de error
    elif web_sta == WEB_LISTEN: #Atiende conexiones al servidor
        try:
            conn, addr = s.accept() #Verifica si hay peticiones
            conn.setblocking(False) #Configura el socket conn como no bloqueante
            web_sta = WEB_REQUEST
        except OSError as e:
            if e.errno == 11:  #Error EAGAIN, cuando no hay peticiones
                pass #Situacion normal duante la escucha de peticiones
            else:
                print("Error web_listen:", e)
                try:
                    s.close()	#Cierra el socket en caso de error
                except OSError:
                    pass
                s = None
                gc.collect()  #Limpia memoria antes de reintentar
                web_sta = WEB_WAIT
    elif web_sta == WEB_REQUEST: #Atiende la peticion HTTP del cliente
        try:
            if gc.mem_free() < 51200: #Verifica RAM libre es menor a 50KB
                gc.collect()	#Libera memoria RAM
            print("Conexion de %s" % str(addr))
            request = conn.recv(1024).decode("utf-8", "ignore") #recepcion de datos desde el socket
            if request: #El cliente envio los datos request = bytes recibidos
                print("Content = %s" % request)
                if "GET /estado_btn" in request:
                    response = f"{but1val},{but2val}" #Respuesta al SetInterval
                else:
                    if "/?led=ON" in request: #Verifica cadena URL recibida
                        led3.value(1) #Activa LED3 
                    if "/?led=OFF" in request:
                        led3.value(0) #Apaga LED3 
                    response = web_page() #Respuesta al toggleclick
                conn.send("HTTP/1.1 200 OK\n")
                conn.send("Content-Type: text/html\n")
                conn.send("Connection: close\n\n")
                conn.setblocking(True) #Evita corte HTML si el buffer se llena
                conn.sendall(response) #Envia la respuesta
                conn.close()
                web_sta = WEB_LISTEN
            else: #El cliente cerro la conexion sin enviar datos
                conn.close()
                web_sta = WEB_WAIT
        except OSError as e:
            if e.errno == 11: #Error EAGAIN, porque aun no hay datos 
                pass #Continua en WEb_REQUEST
            else: 
                conn.close() #Cierra la conexion por error de conexion
                print("Error web_request:", e)
                web_sta = WEB_WAIT
    elif web_sta == WEB_WAIT: #Tiempo de espera para reiniciar WEB
        cnt5 = cnt5 + 1
        if cnt5 > 9999:
            cnt5 = 0
            web_sta = WEB_INIT

with open("index.html", "r", encoding="utf-8") as f:
    HTML_TEMPLATE = f.read() #Carga el archivo HTML de la pagina WEB
    
def web_page():
    checked_attr = "checked" if led3.value() == 1 else "" #determina el estado del check
    btn1_text = "ON" if but1val == 1 else "OFF"	#determina el texto de But1
    btn2_text = "ON" if but2val == 1 else "OFF" #determina el texto de But2
    btn1_color = "#28a745" if but1val == 1 else "#6c757d" #define el color de But1
    btn2_color = "#28a745" if but2val == 1 else "#6c757d" #define el color de But2
    return (
        HTML_TEMPLATE.replace("__CHECKED_ATTR__", checked_attr)
        .replace("__BTN1_TEXT__", btn1_text)
        .replace("__BTN2_TEXT__", btn2_text)
        .replace("__BTN1_COLOR__", btn1_color)
        .replace("__BTN2_COLOR__", btn2_color)
    )

timeold = time.ticks_ms() #lectura del contador de tiempo inicial
while True: #Bucle principal para control de llamadas concurrentes. 
    timenow = time.ticks_ms() #Inicia el contador tiempo en ms
    if time.ticks_diff(timenow, timeold) >= 0: #Base de tiempo para 1ms
        timeold = time.ticks_add(timeold, 1) #Actualiza la variable contador de tiempo
        loop()	#Bucle principal

