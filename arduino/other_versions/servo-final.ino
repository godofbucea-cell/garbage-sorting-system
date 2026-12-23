#include <Servo.h>

Servo servo1; 
Servo servo2;  
Servo servo3;
//Servo servo4;
int PWMA=6;
int PWMB=7;
int AIN1=8;
int AIN2=10;
int BIN1=9;
int BIN2=11;

void setup() {
  servo1.attach(2);  
  servo2.attach(3); 
  servo3.attach(5); 
  Serial.begin(9600);
  servo1.write(85);
  servo2.write(95);
  servo3.write(95);
  pinMode(PWMA,OUTPUT);
	pinMode(AIN1,OUTPUT);
	pinMode(AIN2,OUTPUT);
	
//	pinMode(PWMB,OUTPUT);
//	pinMode(BIN1,OUTPUT);
//	pinMode(BIN2,OUTPUT);
}

void loop() {
  move(1,200,1);
//	move(2,150,1);
  if(Serial.available() > 0){
    char val = Serial.read();
    if(val == '1'){
      move(1,200,2);
//	    move(2,150,2);
      servo1.write(30);
      delay(800);
      servo1.write(85);
    }
    if(val == '2'){
      move(1,200,2);
//	    move(2,150,2);
      servo1.write(130);
      delay(700);
      servo1.write(85);
    }
    if(val == '3'){
      move(1,200,2);
//	    move(2,150,2);
      servo2.write(130);
      delay(800);
      servo2.write(95);
      servo3.write(50);
      delay(800);
      servo3.write(95);
    }
    if(val == '4'){
      move(1,200,2);
//	    move(2,150,2);
      servo2.write(130);
      delay(800);
      servo2.write(95);
      servo3.write(150);
      delay(800);
      servo3.write(95);
    }
  }
}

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
//	else
//	{
//		digitalWrite(BIN1,pin1);
//		digitalWrite(BIN2,pin2);
//		analogWrite(PWMB,pwm);
//	}
}
