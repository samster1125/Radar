Communication methods:
UART2 is used to communicate with Host PC
UART1 is used to communicate with Bluetooth module
TIM2 Channel 1 is used to communicate to servo via PWM signal
TIM6 is used as a counter to count how long a wave is sent out and retrieved by Ultra-Sonic sensor
GPIO Input and output is used to communicate with Ultra-Sonic sensor

Pin connections:
Servo connections: 5V, GND, A0 for PWM signal (TIM2 CH1)
Ultra-Sonic Sensor: 5V, GND, C8 for TRIG (GPIO Output), C9 for ECHO (GPIO Input)
Bluetooth: 5V, GND, Standard connections for UART1 TX and RX
LCD: Standard connections used in Lab 6

Python script:
use command: pip install numpy matplotlib bleak
Python interpreter should be 3.10 or 3.11 -- script will not work with newest version

