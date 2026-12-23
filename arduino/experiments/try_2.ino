#include <Servo.h>

Servo servo1;

void setup() {
  servo1.attach(3);
  servo1.write(90);
}

void loop() {
  servo1.write(80);
  delay(1000);
  servo1.write(120);
  delay(1000);
}
