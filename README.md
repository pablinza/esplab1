# ESPLAB1 pablinza@me.com
Programación del modulo base ESP32-WROOM-32 con lenguaje Python [--> Sitio Oficial](https://micropython.org) <br />
Repositorio con las practicas desarrolladas en la asignatura Microcontroladores de la Carrera Ingenieria Electronica <br />
El IDE utilizado para la programación en lenguaje Python es __Thonny__ disponible de forma gratuita en su sitio oficial [ --> Click](https://thonny.org/) <br />
El firmware para carga del interprete al __ESP32-WROOM__ lo encuentras en el siguiente enlace [ --> Click](https://micropython.org/download/ESP32_GENERIC/) <br />
Para cargar el firmware al ESP32 puedes utilizar __esptool__ por linea de comandos, dejo mas detalles del uso [--> Click](https://docs.espressif.com/projects/esptool/en/latest/esp32/), o utilizar directamente __Thonny__ a traves del menu "Tools->Option->Interpreter" (Recomendado). <br />
Cada carpeta del proyecto tiene el nombre precedido por el numero de actividad y en su estructura encontrara el programa principal con el nombre __main.py__ y archivos adicionales que contienen las funciones de forma local <br />

## Configuración ESP32 con el IDE
En el siguiente enlace [--> Click](https://youtu.be/yIyk5peV_0U) dejo un video que muestra la preparación del __ESP32-WROOM__ para su programación con el IDE __Thonny__, la creación de un programa inicial y su implementación en circuito.
<p align="center">
  <img src="/images/espdevkit.png"></img>
</p> <br />

Programa base __main.py__ que destella un LED conectado al pin GPIO13.

```c
#include <xc.h>
volatile uint8_t tickms;
void taskLED(void);
void setupMCU(void);
void __interrupt(TIMER0_OVF_vect_num) t0_isr(void) //Interrupcion
{
    TCNT0 += 5; //Actualiza el contador
    tickms = 1; //Activa bandera
}
int main(void) //Programa principal
{
    setupMCU(); //Configura el MCU
    while(1)
    {
        if(tickms) //Cada 1ms
        {
            tickms = 0; //limpia bandera
            taskLED(); //Destella LED
        }
    }
    return 0;
}
void taskLED(void) //Ejecucion cada 1ms
{
    static uint16_t cnt = 0;
    if(cnt++ > 999)
    {
        cnt = 0;
        PORTB |= _BV(PB5); //Nivel alto en PB5
    }
    if(cnt == 100) PORTB &= ~_BV(PB5); //Nivel bajo en PB5
}
void setupMCU(void)
{
  DDRB |= _BV(PB5); //PB5 salida led 13(UNO) 
  PORTB &= ~_BV(PB5);  //PB5 en nivel bajo
  /* CONFIGURACION TIMER0 1MS Fosc=16MHz */
  TCCR0A = 0x00; //Modo normal
  TCCR0B = 0x03; //Ajuste Divisor CS=1:64 
  TCNT0 = 5; //TCNT0=255-(0.001*Fosc/64)=05
  TIMSK0 |= _BV(TOIE0); //Activa interrupcion del T0
  SREG = _BV(SREG_I);   //Habilitador Global de interrupcion  
}
```

La referencia rápida para la programación de nuestro ESP32 con Python se encuentra en este sitio [https://docs.micropython.org/en/latest/esp32/quickref.html], se vera en lo posible hacer uso de interrupciones y llamadas con temporizador.

## Lista de practicas de programación del ESP32
### - P01 - Destello de Luz Secuencial   [APPBASE]
  <p align="center">
  <img src="/images/ap1schm.png"></img> </p>

El programa destella los leds conectados al __MCU__ con frecuencia y ciclo de trabajo diferente, donde se utiliza la interrupcion del temporizador T0 de 8-bit configurado a 1ms. La rutina de interrupcion ISR para el temporizador activa la bandera __[tickms]__ que servira para la ejecucion concurrente de dos tareas dentro del bucle __while__ del programa principal. Se muestra un video que resume la implementacion de este ejercicio -> (https://youtu.be/NJdLbTnSewY)

### - P02 - Control de Trafico Vehicular [APTRAFFIC]
<p align="center">
  <img src="/images/ap2schm.png"></img> </p>

El programa muestra un ejemplo de como implementar un controlador de trafico para dos fases (interseccion de calles), utilizando la interrupcion del temporizador __T0__ como base de tiempo para la ejecucion concurrente de tareas en el programa principal. Ademas se adiciona una entrada de alerta __SW1__ que se activa en caso de falla ocasionando que el controlador ingrese en modo de mantenimiento. En el modo mantenimiento las luces amarillas destellaran de manera intermitente. Se muestra un video que resume la implementacion de este ejercicio -> (https://youtu.be/Jv13aEqfWio)

### - P03 - Monitor de Datos Serial ADC  [APMONITOR]
<p align="center">
  <img src="/images/ap3schm.png"></img> </p>
  
En esta practica se elabora un programa para realizar la lectura de los canales analogicos __ADC0__ y __ADC1__, y la lectura del estado que tiene el pulsador __SW1__. Las tareas se ejecutan de forma concurrente en el programa principal utilizando como base de tiempo la interrupcion del temporizador __T0__. Adicionalmente se envia por el puerto serie UART un mensaje con el resultado de la conversion ADC y estado del pulsador. La implementacion utiliza como fuente ADC un joystick de doble eje y como salida una interfaz con graficas en PC. Se muestra un video que resume la implementacion de este ejercicio -> https://youtu.be/8IlJ8GXfN9w

### - P04 - Controlador para Servomotor  [APSERVO]
<p align="center">
  <img src="/images/ap4schm.png"></img>
</p>

Se elabora un programa que muestra como controlar la posicion de un servomotor __SG90__, donde el control de movimiento o posicion del eje servomotor se realiza con escala en porcentaje de 0% a 100%. Ademas se realiza la lectura de un sensor de distancia por ultrasonido __SR04__ para detectar la presencia de un objeto y desplazar una barra conectada el eje del sermovotor. El programa hace uso de la interrupcion del temporizador __T0__ para la ejecucion de tareas concurrentes dentro del programa principal y el temporizador __T2__ para la modulacion PWM del servomotor. Se muestra un video que resume la implementacion de este ejercicio -> (https://youtu.be/Tx3MUrLRV2k)

### - P05 - Control de Teclado con Pantalla LCD [APKEYPAS]
<p align="center">
  <img src="/images/ap5schm.png"></img>
</p>

Programa que muestra el uso de un teclado matricial 3x4 para la lectura de una contraseña de cuatro digitos y proceder con su validacion, mostrando el resultado en una pantalla LCD 16x2. Durante el proceso la pantalla muestra el ingreso de los datos y un mensaje indicando si la contraseña fue aceptada o rechazada, permitiendo como maximo tres intentos antes de bloquear el acceso, que unicamente se restaura reiniciando el programa. Se utiliza el __T0__ como base de tiempo para la ejecucion de tareas concurrentes. Se muestra un video que resume la implementacion de este ejercicio -> (https://youtu.be/O6bSSGe-Zgg)

 <br />
Autor: Pablo Zarate, puedes contactarme a pablinza@me.com / pablinzte@gmail.com.  <br />
Visita mi Blog  [Blog de Contenidos](https://pablinza.blogspot.com/). <br />
Visita mi Canal [Blog de Contenidos](http://www.youtube.com/@pablozarate7524). <br />
Santa Cruz - Bolivia 
<br clear="left"/>
