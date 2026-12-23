#define TRIG1 15
#define ECHO1 14
#define TRIG2 17
#define ECHO2 16
#define TRIG3 19
#define ECHO3 18
#define TRIG4 21
#define ECHO4 20

int a = 0, b = 0, c = 0, d = 0; // 四个超声波的计数
float dis1, dis2, dis3, dis4;     // 距离

const float criticalDistance = 10.0; // 设置临界距离（单位：厘米）
const int critical = 10;            // 设置临界次数

long microsecondsToCentimeters(long microseconds) {
  return microseconds / 29 / 2;
}

float measureDistance(int trigPin, int echoPin) {
  long duration, cm;
  pinMode(trigPin, OUTPUT);
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  pinMode(echoPin, INPUT);
  duration = pulseIn(echoPin, HIGH);
  cm = microsecondsToCentimeters(duration);

  if (cm > 1000 || cm <= 0) {
    cm = 1;
  }
  return cm;
}

void measureDistance(int trigPin, int echoPin, float& dis, int& count) {
  dis = measureDistance(trigPin, echoPin);
  if (dis <= criticalDistance) {
    count++;
    if (count >= critical) {
      Serial.write('a' + (trigPin - TRIG1) / 2);  // 根据trigPin选择字符
      delay(500);
    }
  }
}

unsigned long lastMeasureTime = 0;  // 上次测量时间
unsigned long interval = 100;        // 每次测量的时间间隔（毫秒）

void setup() {
  Serial.begin(9600);
}

void loop() {
  unsigned long currentMillis = millis();
  
  if (currentMillis - lastMeasureTime >= interval) {
    lastMeasureTime = currentMillis;

    // 测量各个传感器的距离
    measureDistance(TRIG1, ECHO1, dis1, a);
    measureDistance(TRIG2, ECHO2, dis2, b);
    measureDistance(TRIG3, ECHO3, dis3, c);
    measureDistance(TRIG4, ECHO4, dis4, d);
  }
}
