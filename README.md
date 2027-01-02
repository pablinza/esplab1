# ESPLAB1 pablinza@me.com
Programación del modulo base ESP32-WROOM-32 con lenguaje Python [--> Sitio Oficial](https://micropython.org) <br />
Repositorio con las practicas desarrolladas en la asignatura Microcontroladores de la Carrera Ingeniería Electrónica <br />
El IDE utilizado para la programación en lenguaje Python es __Thonny__ disponible de forma gratuita en su sitio oficial [ --> Click](https://thonny.org/) <br />, también puedes posible utilizar __Visual Code__ con alguna de las extensiones disponible como ser Micropico o Pymakr.
El firmware para carga del interprete al __ESP32-WROOM__ lo encuentras en el siguiente enlace [ --> Click](https://micropython.org/download/ESP32_GENERIC/) <br />
Para cargar el firmware al ESP32 puedes utilizar __esptool__ por linea de comandos, dejo mas detalles del uso [--> Click](https://docs.espressif.com/projects/esptool/en/latest/esp32/), o utilizar directamente __Thonny__ a través del menú "Tools->Option->Interpreter" (Recomendado). <br />
Cada carpeta del proyecto tiene el nombre precedido por el numero de actividad y en su estructura encontrara el programa principal con el nombre __main.py__ y archivos adicionales que contienen las funciones de forma local <br />

## Configuración ESP32 con el IDE
En el siguiente enlace [--> Click](https://youtu.be/wHSbDzvcbXE) dejo un vídeo que muestra la preparación del __ESP32-WROOM__ para su programación con el IDE __Thonny__, la creación de un programa inicial y su implementación en circuito.
<p align="center">
  <img src="/images/espdevkit.png"></img>
</p> <br />

Programa de prueba __main.py__ que destella un LED conectado al pin GPIO13.

```python
import machine, time
led = machine.Pin(13, machine.Pin.OUT) #Pin GPIO13 como salida
while True:
    led.toggle() #Cambio de nivel logico 
    time.sleep(1)  #Espera de 1.0 segundos
```

Programa base __main.py__ para concurrencia de llamadas
```python
import machine, time
def loop():		#Bucle principal con periodo de 1ms 
    tarea1()	#Primera tarea
    tarea2()	#Segunda tarea
    tarea3()	#Tercera tarea

timeold = time.ticks_ms() #lectura del contador de tiempo inicial
while True: #Bucle principal para control de llamadas concurrentes. 
    timenow = time.ticks_ms() #Inicia el contador tiempo en ms
    if time.ticks_diff(timenow, timeold) >= 0: #Base de tiempo para 1ms
        timeold = time.ticks_add(timeold, 1) #Actualiza la variable contador de tiempo
        loop()
```
La referencia rápida para la programación de nuestro ESP32 con Python se encuentra en este sitio [https://docs.micropython.org/en/latest/esp32/quickref.html], se vera en lo posible hacer uso de interrupciones y llamadas con temporizador.

## Lista de practicas de programación del ESP32
### - P01 - Lectura y control I/O Digital [AP01BASE]
  <p align="center">
  <img src="/images/ap01base.png"></img> </p>

El programa destella dos leds conectados al los pines GPIO13 y GPIO14 con frecuencia y ciclo de trabajo diferentes, además realiza la lectura de un pulsador presente en el pin GPIO25 del __ESP32__. Todo se lleva a cabo desde un bucle principal __loop__ que se ejecuta utilizando el temporizador T0 a intervalos de 1ms, desde este bucle se llama de manera concurrente las tareas que controlan cada unos de los pines utilizando. En el caso de la lectura de pulsador __but1__ se implementa una maquina de estado estado finito (_FSM_) como filtro anti-rebote (debounce) considerando un tiempo mínimo de 200ms para confirmación del estado OPEN/CLOSE del pulsador. Se muestra un vídeo que resume la implementación de este ejercicio -> (https://youtu.be/TwxPoMZZwyg)

### - P02 - Lectura y Control I/O Analogico [AP02BASE]
<p align="center">
  <img src="/images/ap02base.png"></img> </p>

El programa muestra como realizar la lectura de dos entradas analógicas utilizando un joystick analógico conectado a los pines __32__( canal xAD4) y __33__(canal yAD5) del modulo ADC1, también se muestra como utilizar los pines __14__(led2) y __27__(led3) como salidas ___PWM__ para controlar el brillo. Adicionalmente se realiza la lectura del pulsador central del joystick conectado al pin __25__ utilizando una interrupciones externa. La estructura del programa mantiene el principio de concurrencia de tareas, siendo la base de tiempo 1ms como intervalo de llamada al bucle principal __loop__. Se muestra un vídeo que resume la implementación de este ejercicio -> (https://youtu.be/qvsrCKNLLLE)

### - P03 - Difusión de datos UDP por Wi-Fi [AP03WIFIUDP]
<p align="center">
  <img src="/images/ap03base.png"></img> </p>
  
El ejercicio de este programa muestra como conectar nuestro __ESP32__ a una red __Wi-Fi__ con SSID y contraseña conocida, el pin __14__(led2) se activara una vez establecida la conexión para que se proceda con la lectura de temperatura y humedad desde un sensor DHT11 conectado al pin __32__(DIO), este sensor utiliza una variante del protocolo 1-Wire y su implementación sera sencilla gracias a la librería __dht__. El programa emitirá un mensaje con los valores del sensor en intervalos de 5 segundos mediante la difusión(Broadcast) en la red conectada usando el protocolo UDP. Para verificar y recibir el mensaje utilizaremos en el ordenador una aplicación que nos permita monitorizar los datos de la red. Algunas herramientas para escuchar datos UDP puede ser __tcpdump__ o __Packet Sender__ que son gratuitas. Se muestra un vídeo que resume la implementación de este ejercicio -> (https://youtu.be/qmnNU1bRYT4)
<br />
 
### - P04 - Control IO con MQTT y Panel Remoto [AP05WIFIMQTT]
<p align="center">
  <img src="/images/ap04base.png"></img> </p>
  
Con la base del ejemplo anterior se adiciona al circuito un pulsador conectado al pin __33__(but2), en este caso se utilizara el protocolo MQTT para conectar a un servidor local MOSQUITTO (https//mosquitto.org) que corre en una PC. Entonces nuestra placa ESP32 publicara los tópicos __"/esp32/but1"__, __"/esp32/but2"__ para enviar el estado de los pulsadores y se suscribirá al tópico __"/esp32/led3"__ para establecer el estado logico del pin __27__(led3).
Para crear la interfaz visual o panel de control utilizaremos NODE-RED (https://nodered.org/docs/getting-started/raspberrypi) instalado en una PC. Como alternativa también esta la aplicación móvil __IoT On-Off__ disponible para iOS y Android en sus tiendas de distribución oficial. Se muestra un vídeo que resume la implementación de este ejercicio -> (https://youtu.be/nbvmDVtxIKE)
 <br />
 
### - P05 - Control IO con HTTP mini-servidor WEB [AP05WIFIWEB]
<p align="center">
  <img src="/images/ap04base.png"></img> </p>
Este ejercicio mantiene el circuito de la practica anterior para mostrar como implementar el monitoreo y control de puertos digitales del ESP32 mediante un navegador WEB. En resumen se implementara un servidor WEB para atender peticiones de clientes mediante HTTP, el microcontrolador responde a través de una pagina WEB liviana que incluye los elementos necesarios para visualizar y controlar el estado de los pines en el ESP32. Se muestra un vídeo que resume la implementación de la practica -> (https://youtu.be/EcvfRwDfDVw)
 <br />
 
### - P06 - Acceso y Programación remota con WEBREPL [AP06WEBREPL] ***En Desarrollo**
<p align="center">
  <img src="/images/ap04base.png"></img> </p>
Esta practica muestra como establecer la conexión remota mediante WIFI y ejecutar las instrucciones de forma directa en el interprete del ESP32 utilizando el WEB+REPL. El objetivo es mostrar como es posible la programación del ESP32 sin necesidad de un cable en caso de un difícil acceso físico al circuito electrónico. 
<br />

Autor: Pablo Zarate, puedes contactarme a pablinza@me.com / pablinzte@gmail.com.  <br />
Visita mi Blog  [Blog de Contenidos](https://pablinza.blogspot.com/). <br />
Visita mi Canal [Blog de Contenidos](http://www.youtube.com/@pablozarate7524). <br />
Santa Cruz - Bolivia 
<br clear="left"/>
