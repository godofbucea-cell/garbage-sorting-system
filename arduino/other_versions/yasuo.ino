#include <Servo.h>

int i=0;

Servo myservo;
int pos;
int servopin=4;//舵机接线

// 定义继电器引脚
int relay1Pin = 7;  // 连接继电器通道7的引脚
int relay2Pin = 9;  // 连接继电器通道8?的引脚
//超声波引脚
int trigPin = 11;    //Trig白
int echoPin = 12;    //Echo黄
long duration, cm, inches;

int servo()
{
    myservo.write(170);
    delay(500);
    myservo.write(85); 
}

void forward(int time)// 电机正转
{
  digitalWrite(relay1Pin, HIGH);  // 通道1打开，电机正转
  digitalWrite(relay2Pin, LOW);   // 通道2关闭
  delay(time);  // 电机正转time毫秒
}

void back(int time)// 电机反转
{
  digitalWrite(relay1Pin, LOW);   // 通道1关闭
  digitalWrite(relay2Pin, HIGH);  // 通道2打开，电机反转
  delay(time);  // 电机反转time毫秒
}

void stop()// 电机停转
{
  digitalWrite(relay1Pin, LOW); 
  digitalWrite(relay2Pin, LOW); 
  i=0;
}

int hongwai(){
  Serial.print(!( digitalRead(13) ));
  delay(1000);
  Serial.println();
  return !( digitalRead(13) );
}

void setup() 
{
  Serial.begin (9600);
  myservo.attach(servopin);//舵机
  pinMode(13, INPUT);   //红外
  Serial.begin(9600);
  pinMode(relay1Pin, OUTPUT);// 设置继电器引脚为输出模式
  pinMode(relay2Pin, OUTPUT);
  myservo.write(85); 
}

void loop() 
{    
  if(i==0){
    hongwai();
  }
//  // Serial.println(i);
  if(hongwai()==1){
    i++;
  }

  if(i>=1)//五次小于阈值推杆工作
  {
    forward(2000);//运行forward函数5s
    back(1000);//back函数运行1s
    servo();//舵机函数
    back(1000);//反转4s
    stop();
  }
}
