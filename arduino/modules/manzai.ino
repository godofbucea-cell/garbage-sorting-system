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
/////////////////////////////////////////////////////////////////
int a=0, b=0, c=0, d=0; // 五个超声波的计数
float dis1, dis2, dis3, dis4; // 距离
const float tuiganDistance = 5.0;//设置推杆检测距离
const float criticalDistance = 2.0; // 设置临界距离（单位：厘米）
const int critical= 1; // 设置临界次数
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
  Serial.begin(115200);
}
/////////////////////////////////////////////////////////////////////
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

void measureDistance1() { //厨余垃圾
  dis1 = measureDistance(TRIG1, ECHO1);
   Serial.print("1=");
   Serial.print(dis1);
   Serial.print("cm");
   Serial.print("  ");
  delay(10);
  if(dis1<=criticalDistance && dis1 != 0){
    a++;
    if(a>=critical){
      // Serial.print("a full"); 
      Serial.write('b');
    }
  }
}

void measureDistance2() { //有害垃圾
  dis2 = measureDistance(TRIG2, ECHO2);
   Serial.print("2=");
   Serial.print(dis2);
   Serial.print("cm");
   Serial.print("  ");
  delay(10);
  if(dis2<=criticalDistance && dis2 != 0){
    b++;
    if(b>=critical){
      // Serial.print("b full"); 
      Serial.write('a');
    }
  }
}

void measureDistance3() { //可回收垃圾
  dis3 = measureDistance(TRIG3, ECHO3);
   Serial.print("3=");
   Serial.print(dis3);
   Serial.print("cm");
   Serial.print("  ");
  delay(10);
  if(dis3<=criticalDistance && dis3 != 0){
    c++;
    if(c>=critical){
      // Serial.print("c full"); 
      Serial.write('b');
    }
  }
}

void measureDistance4() { //其他垃圾
  dis4 = measureDistance(TRIG4, ECHO4);
   Serial.print("4=");
   Serial.print(dis4);
   Serial.print("cm");
   Serial.println();
  delay(10);
  if(dis4<=criticalDistance && dis4 != 0){
    d++;
    if(d>=critical){
      // Serial.print("d full"); 
      Serial.write('c'); 
    }
  }
}
//主函数部分
void loop() {
  // measureDistance1();
  // measureDistance2();
  // measureDistance3();
  // measureDistance4();
  
}
