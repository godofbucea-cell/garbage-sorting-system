#include <Servo.h>

Servo myservo;
unsigned long previousMillis = 0;
const long interval = 1000;  // 设置每个动作持续的时间（毫秒）
int pos = 0;  // 舵机角度

void setup() {
  myservo.attach(3);
}

void loop() {
  unsigned long currentMillis = millis();  // 获取当前时间

  if (currentMillis - previousMillis >= interval) {  
    previousMillis = currentMillis;  // 记录最后一次更新时间

    // 改变舵机角度
    if (pos == 0) {
      pos = 170;  // 设置下一个角度为170度
    } else {
      pos = 0;  // 设置下一个角度为0度
    }
    myservo.write(pos);  // 控制舵机到指定角度
  }
}
