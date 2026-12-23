#include <Servo.h>
///////////////////////////////////////////////////////////////////
//all_超声波定义
#define TRIG5 21 //检测物体启动推杆的超声波
#define ECHO5 20 //1为其他垃圾，2为可回收垃圾，3为厨余垃圾，4为有害垃圾

//////////////////////////////////////////////////////////////////
//all_舵机定义     
Servo servo4; //推杆的舵机
/////////////////////////////////////////////////////////////////
//all_电机定义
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
int e=0; // 五个超声波的计数
float dis5; // 距离

const float tuiganDistance = 5.0;//设置推杆检测距离
const int tuigancritical= 10; // 设置推杆临界次数

long microsecondsToCentimeters(long microseconds) {
   return microseconds / 29 / 2;
}
/////////////////////////////////////////////////////////////////
int i=0;
long duration, cm, inches;
/////////////////////////////////////////////////////////////////
//初始化部分
void setup() {
  servo4.attach(2); 
  Serial.begin(9600);
  servo4.write(85);
  pinMode(PWMA,OUTPUT);
  pinMode(AIN1,OUTPUT);
  pinMode(AIN2,OUTPUT);
  pinMode(PWMB,OUTPUT);
  pinMode(BIN1,OUTPUT);
  pinMode(BIN2,OUTPUT);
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
/////////////////////////////////////////////////////////////////////
//推杆所需动作函数
int servo()
{
    servo4.write(150);
    delay(500);
    servo4.write(85);
    delay(500);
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
/////////////////////////////////////////////////////////////////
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
int measureDistance5() { 
  dis5 = measureDistance(TRIG5, ECHO5);
//   Serial.print("5=");
//   Serial.print(dis5);
//   Serial.print("cm");
//   Serial.println();
  delay(10);
  if(dis5<=tuiganDistance){
    e++;
    if(e>=tuigancritical){
      delay(500); 
      return 1;
    }else
      return 0;
  }
}

void yasuojigou(){
    forward();//运行forward函数5s
    delay(1000);
    back();//back函数运行1s
    delay(1500);
    servo();//舵机函数
    back();//反转4s
    delay(4000);
    stop();
}

//////////////////////////////////////////////////////////////
//主函数部分
void loop() {

}
