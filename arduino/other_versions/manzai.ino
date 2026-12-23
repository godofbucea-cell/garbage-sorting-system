#define TRIG1 15
#define ECHO1 14

#define TRIG2 17
#define ECHO2 16

#define TRIG3 19
#define ECHO3 18

#define TRIG4 21
#define ECHO4 20

//int trigPin = 11;    //Trig白
//int echoPin = 12;    //Echo黄
//long duration, cm, inches;

int a=0, b=0, c=0, d=0; // 四个超声波的计数
float dis1, dis2, dis3, dis4; // 距离

const float criticalDistance = 10.0; // 设置临界距离（单位：厘米）
const int critical= 10; // 设置临界次数

long microsecondsToCentimeters(long microseconds) {
   return microseconds / 29 / 2;
}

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

void measureDistance1() { 
  dis1 = measureDistance(TRIG1, ECHO1);
  // Serial.print("1=");
  // Serial.print(dis1);
  // Serial.print("cm");
  // Serial.print("  ");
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

void measureDistance2() { 
  dis2 = measureDistance(TRIG2, ECHO2);
  // Serial.print("2=");
  // Serial.print(dis2);
  // Serial.print("cm");
  // Serial.print("  ");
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

void measureDistance3() { 
  dis3 = measureDistance(TRIG3, ECHO3);
  // Serial.print("3=");
  // Serial.print(dis3);
  // Serial.print("cm");
  // Serial.print("  ");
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

void measureDistance4() { 
  dis4 = measureDistance(TRIG4, ECHO4);
  // Serial.print("4=");
  // Serial.print(dis4);
  // Serial.print("cm");
  // Serial.println();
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

void setup() {
   Serial.begin(9600); 
}

void loop() {
  measureDistance1();
  measureDistance2();
  measureDistance3();
  measureDistance4();
}
