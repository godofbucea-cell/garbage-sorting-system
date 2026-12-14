#include <Servo.h>

Servo servo1;
Servo servo2;
Servo servo3;
Servo servo4;

int i = 0;              // 当前角度
int targetAngle = 0;     // 目标角度
unsigned long previousMillis = 0;  // 记录上次更新的时间
unsigned long interval = 100;      // 角度变化的间隔时间 (毫秒)

void setup() {
  // 将伺服电机连接到指定引脚
  servo1.attach(3);
  servo2.attach(4);
  servo3.attach(5);
  servo4.attach(6);
}

void loop() {
  // 获取当前的时间
  unsigned long currentMillis = millis();

  // 检查是否到达设定的时间间隔
  if (currentMillis - previousMillis >= interval) {
    // 保存当前时间
    previousMillis = currentMillis;

    // 更新角度
    if (i < targetAngle) {
      i++;  // 逐步增加角度
    } else if (i > targetAngle) {
      i--;  // 逐步减少角度
    }

    // 更新伺服电机的角度
    servo1.write(i);
    servo2.write(i);
    servo3.write(i);
    servo4.write(i);
  }

  // 检查是否需要切换目标角度
  if (i == 180) {
    targetAngle = 0;  // 目标角度为0度
  } else if (i == 0) {
    targetAngle = 180;  // 目标角度为180度
  }
}
