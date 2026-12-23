#include <Servo.h>

Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;

void setup() {
  servo1.attach(3);
  servo2.attach(4);
  servo3.attach(5);
  servo4.attach(6);
  

}

void loop() {
    servo1.write(60);
    servo2.write(10);
    servo3.write(10);
    servo4.write(10);
    delay(2000);
    servo1.write(150);
    servo2.write(170);
    servo3.write(170);
    servo4.write(170);
    delay(200);
    servo1.write(90);
    servo2.write(10);
    servo3.write(10);
    servo4.write(10);
    delay(2000);
}
