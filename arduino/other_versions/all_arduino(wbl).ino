#include <Servo.h>
///////////////////////////////////////////////////////////////////
//all_超声波定义
#define TRIG1 15 //1-4为检测满载的超声波
#define ECHO1 14 //1为其他垃圾，2为可回收垃圾，3为厨余垃圾，4为有害垃圾

#define TRIG2 17
#define ECHO2 16

#define TRIG3 19
#define ECHO3 18

#define TRIG4 21
#define ECHO4 20

#define TRIG5 23 //检测物体启动推杆的超声波
#define ECHO5 22

//////////////////////////////////////////////////////////////////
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
int a=0, b=0, c=0, d=0, e=0; // 五个超声波的计数
float dis1, dis2, dis3, dis4, dis5; // 距离

const float tuiganDistance = 5.0;//设置推杆检测距离
const float criticalDistance = 7.0; // 设置临界距离（单位：厘米）
const int critical= 10; // 设置临界次数
const int tuigancritical= 10; // 设置推杆临界次数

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
  servo2.write(90);
  servo3.write(90);
  servo4.write(80);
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
  if(mode!=1)
  {
    pin1=LOW;
    pin2=LOW;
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
    servo4.write(80);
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

void measureDistance1() { //其他垃圾
  dis1 = measureDistance(TRIG1, ECHO1);
  Serial.print("1=");
  Serial.print(dis1);
  Serial.print("cm");
  Serial.print("  ");
  delay(10);
  if(dis1<=criticalDistance){
    a++;
    if(a>=critical){
      // Serial.print("a full"); 
      Serial.write('a');
      delay(500);
    }
  }
}

void measureDistance2() { //可回收垃圾
  dis2 = measureDistance(TRIG2, ECHO2);
  Serial.print("2=");
  Serial.print(dis2);
  Serial.print("cm");
  Serial.print("  ");
  delay(10);
  if(dis2<=criticalDistance){
    b++;
    if(b>=critical){
      // Serial.print("b full"); 
      Serial.write('b');
      delay(500);
    }
  }
}

void measureDistance3() { //厨余垃圾
  dis3 = measureDistance(TRIG3, ECHO3);
  Serial.print("3=");
  Serial.print(dis3);
  Serial.print("cm");
  Serial.print("  ");
  delay(10);
  if(dis3<=criticalDistance){
    c++;
    if(c>=critical){
      // Serial.print("c full"); 
      Serial.write('c');
      delay(500);
    }
  }
}

void measureDistance4() { //有害垃圾
  dis4 = measureDistance(TRIG4, ECHO4);
  Serial.print("4=");
  Serial.print(dis4);
  Serial.print("cm");
  Serial.println();
  delay(10);
  if(dis4<=criticalDistance){
    d++;
    if(d>=critical){
      // Serial.print("d full"); 
      Serial.write('d');
      delay(500); 
    }
  }
}
int measureDistance5() { 
  dis5 = measureDistance(TRIG5, ECHO5);
 Serial.print("5=");
 Serial.print(dis5);
 Serial.print("cm");
 Serial.println();
  delay(10);
  if(dis5<=tuiganDistance){
    d++;
    if(d>=tuigancritical){
      delay(500); 
      return 1;
    }else
      return 0;
  }
}


//////////////////////////////////////////////////////////////
//主函数部分
void loop() {
  if(Serial.available() > 0){ 
    char val = Serial.read();
    if(val == '1'){  //有害垃圾
      servo2.write(120);
      delay(800);
      servo2.write(87);
      delay(800);
    }
    if(val == '2'){  //可回收垃圾
      servo1.write(120);
      delay(800);
      servo1.write(87);
      delay(800);
    }
    if(val == '3'){  //其他垃圾
      servo1.write(60);
      delay(800);
      servo1.write(87);
      delay(800);
    }
    if(val == '4'){  //厨余垃圾
      servo2.write(60);
      delay(800);
      servo2.write(87);
      delay(800);
    }
  }
  if(i==0){
    measureDistance5();
  }
  if(measureDistance5()==1){
    i++;
  }
  if(i>=5)//五次小于阈值推杆工作
  {
    forward();//运行forward函数5s
    delay(10000);
    back();//back函数运行1s
    delay(6000);
    servo();//舵机函数
    back();//反转4s
    delay(4000);
    stop();
    measureDistance1();
    measureDistance2();
    measureDistance3();
    measureDistance4();
  }
}
