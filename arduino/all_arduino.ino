#include <Servo.h>
///////////////////////////////////////////////////////////////////
// 系统状态定义
enum SystemState {
  RUNNING1,          // 传送带1正常运行，传送带2暂停
  RUNNING2,           // 传送带1暂停，传送带2正常运行
  CLASSIFYING       // 分类动作进行中，传送带1暂停，传送带2暂停
};
SystemState currentState1 = RUNNING1;
///////////////////////////////////////////////////////////////////
//all_超声波定义
#define TRIG1 15 //只使用了2号和4号的超声波，2号超声波在第一个传送带上，4号超声波在第二个传送带上
#define ECHO1 14
#define TRIG2 21
#define ECHO2 20
#define TRIG3 19
#define ECHO3 18
#define TRIG4 17
#define ECHO4 16
/////////////////////////////////////////////////////////////////
//all_舵机定义                     
Servo servo1; //最上面的舵机，和2为一组
Servo servo2;
Servo servo3; //第二组舵机
Servo servo4; //推杆的舵机
/////////////////////////////////////////////////////////////////
//all_电机定义
//A为传送带的电机
int PWMA=6;
int AIN1=8;
int AIN2=10;
//B为推杆的电机
int PWMB=7;
int BIN1=9;
int BIN2=11;
// 设置最大电机速度
#define MAX_SPEED 255  // PWM最大值，电机最快速度
/////////////////////////////////////////////////////////////////
int num_temp = 0;
int num = 0;
unsigned long lastServoMoveTime = 0;
unsigned long RUNNING2Time = 0;
int a=0, b=0, c=0, d=0, e=0; // 五个超声波的计数
float dis1, dis2, dis3, dis4, dis5; // 距离
const float criticalDistance1 = 10.0; // 设置临界距离（单位：厘米）
const float criticalDistance2 = 7.0; // 设置临界距离（单位：厘米）
const int critical= 4; // 设置临界次数

long microsecondsToCentimeters(long microseconds) {
   return microseconds / 29 / 2;
}
/////////////////////////////////////////////////////////////////
int i=0;
int pos;
long duration, cm, inches;
/////////////////////////////////////////////////////////////////
//初始化部分
void setup() {
  servo1.attach(2);  
  servo2.attach(3); 
  servo3.attach(5); 
  servo4.attach(29); 
  Serial.begin(115200);
  servo1.write(90);
  servo2.write(160);
  servo3.write(90);
  servo4.write(90);
  pinMode(PWMA,OUTPUT);
  pinMode(AIN1,OUTPUT);
  pinMode(AIN2,OUTPUT);
  pinMode(PWMB,OUTPUT);
  pinMode(BIN1,OUTPUT);
  pinMode(BIN2,OUTPUT);
  lastServoMoveTime = millis();  // 更新舵机动作时间
  RUNNING2Time = millis(); //更新传送带2动作时间
}
///////////////////////////////////////////////////////////////////
//万能电机驱动函数
void move(int motor,int  pwm,int mode)
{
  boolean pin1=HIGH;
  boolean pin2=LOW;
  if(mode == 2)
  {
    pin1=LOW;
    pin2=LOW;
  }
  if(mode == 3)
  {
    pin1=LOW;
    pin2=HIGH;
  }
  if(motor==1)
  {
    digitalWrite(AIN1,pin1);
    digitalWrite(AIN2,pin2);
    analogWrite(PWMA,pwm);
  }
  else
  {
    digitalWrite(BIN1,pin1);
    digitalWrite(BIN2,pin2);
    analogWrite(PWMB,pwm);
  }
}

// 电机正转函数
void forward() {
  digitalWrite(BIN1, HIGH);  // 通道1打开，电机正转
  digitalWrite(BIN2, LOW);   // 通道2关闭
  analogWrite(PWMB, MAX_SPEED);  // 设置最大PWM值
}

// 电机反转函数
void back() {
  digitalWrite(BIN1, LOW);   // 通道1关闭，电机反转
  digitalWrite(BIN2, HIGH);  // 通道2打开
  analogWrite(PWMB, MAX_SPEED);  // 设置最大PWM值
}

// 电机停止函数
void stop() {
  digitalWrite(BIN1, LOW);   // 通道1关闭
  digitalWrite(BIN2, LOW);   // 通道2关闭
  analogWrite(PWMB, 0);      // 设置PWM值为0，停止电机
  i=0;
}
//超声波测距部分
float measureDistance(int pingPin, int echoPin) { //测距函数
    long duration, cm;
    pinMode(pingPin, OUTPUT);
    digitalWrite(pingPin, LOW);
    delayMicroseconds(2);
    digitalWrite(pingPin, HIGH);
    delayMicroseconds(10);
    digitalWrite(pingPin, LOW);
    pinMode(echoPin, INPUT);
    duration = pulseIn(echoPin, HIGH);
    cm = microsecondsToCentimeters(duration);
    if(cm>1000){
      cm=1;
    }
    return cm;
}
// 新增物体检测状态机
enum DetectionState {
  NO_OBJECT,      // 无物体
  OBJECT_ENTERING,// 物体进入检测区
  OBJECT_PRESENT, // 物体完全进入
  OBJECT_LEAVING  // 物体离开检测区
};
DetectionState detectState = NO_OBJECT;
int measureDistance1() {
  static unsigned long lastCheckTime = 0;
  static bool lastStatus = false;
  const unsigned long checkInterval = 100; // 检测间隔100ms

  // 非阻塞检测
  if (millis() - lastCheckTime < checkInterval) {
    return 0;
  }
  lastCheckTime = millis();

  // 获取当前距离状态
  dis1 = measureDistance(TRIG2, ECHO2);
  bool currentStatus = (dis1 <= criticalDistance1 && dis1 != 0);

  // 状态转移判断
  switch(detectState) {
    case NO_OBJECT:
      if (currentStatus) {
        detectState = OBJECT_ENTERING;
      }
      break;
      
    case OBJECT_ENTERING:
      if (currentStatus) {
        detectState = OBJECT_PRESENT;
      } else {
        detectState = NO_OBJECT; // 短暂触发忽略
      }
      break;
      
    case OBJECT_PRESENT:
      if (!currentStatus) {
        detectState = OBJECT_LEAVING;
      }
      break;
      
    case OBJECT_LEAVING:
      if (!currentStatus) {
        detectState = NO_OBJECT;
        return 1; // 完整通过时返回触发信号
      }
      break;
  }
  return 0;
}

int measureDistance2() { //其他垃圾
  dis2 = measureDistance(TRIG4, ECHO4);
//   Serial.print("2=");
//   Serial.print(dis2);
//   Serial.print("cm");
//   Serial.println();
  delay(10);
  if(dis2<=criticalDistance2 && dis2 != 0){
    delay(500);
    return 1;
  }else{
    return 0;
  }
 }
bool fenjian(char val) {
  // 定义舵机动作参数结构体
  struct ServoAction {
    Servo* targetServo;  // 操作的舵机对象
    int angle1;          // 第一步动作角度
    int delay1;          // 第一步延时(ms)
    int angle2;          // 第二步复位角度
    int delay2;          // 第二步延时(ms)
  };

  // 辅助函数：执行舵机动作并更新时间戳
  auto executeAction = [](const ServoAction& action) {
    action.targetServo->write(action.angle1);
    delay(action.delay1);
    action.targetServo->write(action.angle2);
    delay(action.delay2);
    lastServoMoveTime = millis();  // 统一更新时间戳
  };

  switch(val) {
    // 有害垃圾 (舵机1动作)
    case '1': {
      static const ServoAction action1 = {&servo1, 40, 1000, 91, 800};
      executeAction(action1);
      return true;
    }

    // 可回收垃圾 (舵机1动作)
    case '2': {
      static const ServoAction action2 = {&servo1, 160, 1000, 91, 800};
      executeAction(action2);
      return true;
    }

    // 其他垃圾 (舵机2+3组合动作)
    case '3': {
      // 第一步：舵机2动作
      servo2.write(90);
      delay(600);
      servo2.write(180);
      delay(200);
      
      // 第二步：舵机3动作
      servo3.write(160);
      delay(600);
      servo3.write(92);
      
      lastServoMoveTime = millis();
      return true;
    }

    // 厨余垃圾 (舵机2+3组合动作)
    case '4': {
      // 第一步：舵机2动作
      servo2.write(90);
      delay(600);
      servo2.write(180);
      delay(200);
      
      // 第二步：舵机3动作
      servo3.write(20);
      delay(600);
      servo3.write(92);
      
      lastServoMoveTime = millis();
      return true;
    }

    default:
      return false;
  }
}
char val_num = 0;
void resumeConveyor() {
  currentState1 = RUNNING1;
  lastServoMoveTime = millis(); // 强制更新时间戳
  RUNNING2Time = millis();
}

void processClassification(char val_num) {
  if(val_num != 0){
    fenjian(val_num);
    val_num = 0;
    lastServoMoveTime = millis(); // 强制更新时间戳
  }
  if (Serial.available() > 0) {
    char val = Serial.read();
    if (fenjian(val)) {
      // 成功分类后立即恢复传送带
      resumeConveyor();
      lastServoMoveTime = millis(); // 强制更新时间戳
    }
  }
}

void handleInactivity() {
  if (millis() - lastServoMoveTime > 15000) {
    // 强制恢复传送带运行
    if (currentState1 != RUNNING1) {
      resumeConveyor();
    }
    lastServoMoveTime = millis();
  }
}
//主函数部分
void loop() {
  // -------------------------------
  switch (currentState1) {
    //-------------------------
    // 状态1: 传送带运行
    //-------------------------
    case RUNNING1: {  //传送带1动，传送带2停
      move(1,255,3);  // 持续运行传送带
      move(2,0,2);
      if (Serial.available() > 0) {
        char val = Serial.read();
        if(val == '1' || val == '2' || val == '3' || val == '4'){
          val_num = val;
          currentState1 = CLASSIFYING;
        }
      }
      // 仅当物体完全通过时触发
      if (measureDistance1()) {
        move(1, 0, 2);
        // num_temp = 1; // 保持与原逻辑兼容
        currentState1 = RUNNING2;
      }
      break;
    }
    //-------------------------
    // 状态2: 传送带暂停
    //-------------------------
    case RUNNING2: {
      RUNNING2Time = millis();
      move(1,0,2);
      move(2,50,1);
      if(measureDistance2()){
        move(2,0,2);
        currentState1 = CLASSIFYING;
        break;
      }
      if (Serial.available() > 0) {
        char val = Serial.read();
        if(val == '1' || val == '2' || val == '3' || val == '4'){
          val_num = val;
          currentState1 = CLASSIFYING;
          RUNNING2Time = millis();
          break;
        }
      }
      // 超时10秒自动恢复
      if (millis() - RUNNING2Time > 10000) {
        resumeConveyor();
        break;
      }
    }
    case CLASSIFYING:{
      move(1,0,2);
      move(2,0,2);
      // 超时10秒自动恢复
      if (millis() - lastServoMoveTime > 10000) {
        servo1.write(40);
        delay(1000);
        servo1.write(90);
        delay(1000);
        resumeConveyor();
        break;
      }
      // 处理分类指令
      processClassification(val_num);//分类程序
      break;
    }
  }
  // 全局无动作检测（兼容所有状态）
  handleInactivity();
  // if(num_temp == 0)
  //   move(1,150,3);
  // if(measureDistance1() && num_temp == 0){
  //   move(1,50,2);
  //   delay(1000);
  //   num_temp = 1;
  // }
  // if(measureDistance2()){
  //   servo4.write(150);
  //   delay(1000);
  //   servo4.write(90);
  //   delay(1000);
  // }
  // if(Serial.available() > 0){  
  //   char val = Serial.read();
  //   num = fenjian(val);
  // }
  // if(num == 1)
  //   num_temp = 0;
  // 5秒无动作检测
  // if (millis() - lastServoMoveTime > 5000) {
  //   num_temp = 0;       // 允许传送带运行
  //   move(1,150,3);      // 强制启动传送带
  //   lastServoMoveTime = millis();  // 重置计时防止重复触发
  // }
}