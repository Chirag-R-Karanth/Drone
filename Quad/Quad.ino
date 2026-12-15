#include <Wire.h>
#include "Control.h"

// 0 = monitor only, 1..4 = individual motor check, 5 = experimental controller
#ifndef MODE
#define MODE 0
#endif
#if MODE < 0 || MODE > 5
#error Invalid MODE
#endif

// Uncomment for read-only 50 Hz CSV. Keep disabled for normal MODE 0 output.
// #define BENCH_STREAM
#if defined(BENCH_STREAM) && MODE != 0
#error Bench streaming requires MODE 0
#endif
#ifdef BENCH_STREAM
float dieC;
// Set only after fitting and calibrating external transducers.
constexpr float voltsPerCount=0, ampsPerCount=0, zeroCurrentCount=0;
#endif

Fusion attitude;
RatePI rollPI,pitchPI,yawPI;
Radio radio;
float bias[3], a[3], w[3];
bool armed=false,ready=false,received=false;
uint32_t lastRx,lastTick,lastPrint,gestureTime;
int outputUs[4];

void stopMotors() {
  armed=false;
  rollPI.sum=pitchPI.sum=yawPI.sum=0;
  for(int &v:outputUs) v=1000;
  digitalWrite(LED_BUILTIN,LOW);
}

void fail() {
  PORTD &= 0xC3;
  stopMotors();
  Serial.println(F("FAULT: check IMU / motion / timing, reset"));
  while(true) {
    digitalWrite(LED_BUILTIN,HIGH); delay(80);
    digitalWrite(LED_BUILTIN,LOW); delay(80);
  }
}

void regWrite(byte reg,byte value) {
  Wire.beginTransmission(0x68);
  Wire.write(reg); Wire.write(value);
  if(Wire.endTransmission()) fail();
}

void fetch(byte reg,byte count) {
  Wire.beginTransmission(0x68);
  Wire.write(reg);
  if(Wire.endTransmission(false) || Wire.requestFrom((byte)0x68,count)!=count
     || Wire.getWireTimeoutFlag()) fail();
}

int16_t word16() {
  uint16_t hi=Wire.read();
  return (int16_t)((hi<<8)|Wire.read());
}

void sample() {
  fetch(0x3A,15);
  if(!(Wire.read()&1)) fail();
  for(float &v:a) v=word16()/8192.0f;
#ifdef BENCH_STREAM
  dieC=word16()/340.0f+36.53f;
#else
  word16(); // temperature
#endif
  for(int i=0;i<3;i++) w[i]=word16()/65.5f-bias[i];
  w[1]=-w[1]; w[2]=-w[2];
}

void setup() {
  pinMode(LED_BUILTIN,OUTPUT);
  DDRD |= 0x3C; // Uno R3 D2..D5
  stopMotors();
  Serial.begin(115200);
  Wire.begin(); Wire.setClock(400000); Wire.setWireTimeout(2000,true);
  regWrite(0x6B,1); delay(100);
  fetch(0x75,1); if(Wire.read()!=0x68) fail();
  regWrite(0x1A,3); regWrite(0x19,0); // filtered 1 kHz
  regWrite(0x1B,8); regWrite(0x1C,8); // 500 deg/s, 4 g
  delay(100);
  float total[3]={};
  for(int j=0;j<600;j++) {
    sample();
    if(fabs(a[0])>.08 || fabs(a[1])>.08 || fabs(a[2]-1)>.1) fail();
    for(int i=0;i<3;i++) {
      if(fabs(w[i])>8) fail();
      total[i]+=w[i];
    }
    delay(5);
  }
  for(int i=0;i<3;i++) bias[i]=(i?-1:1)*total[i]/600;
  while(Serial.available()) Serial.read();
  lastTick=micros();
}

// Raise all four lines together, then end each pulse independently.
void pulses() {
  uint32_t start=micros();
  PORTD |= 0x3C;
  byte pending=0x3C;
  while(pending) {
    unsigned long elapsed=micros()-start;
    for(byte i=0;i<4;i++) if(elapsed>=(unsigned)outputUs[i])
      pending &= ~(4<<i);
    PORTD=(PORTD&0xC3)|pending;
  }
}

void loop() {
  uint32_t now=micros();
  if(now-lastTick<5000) return;
  uint32_t period=now-lastTick;
  lastTick=now;
  if(period>7500 && MODE) fail();
  float dt=period*1e-6f;
  while(Serial.available()) {
    if(radio.feed(Serial.read())) { received=true; lastRx=now; }
  }
  if(now-lastRx>100000UL) received=false;
  sample();
  attitude.update(a[0],a[1],a[2],w[0],w[1],w[2],dt);
  int *c=radio.ch;
  if(!received || fabs(attitude.roll)>45 || fabs(attitude.pitch)>45 ||
     fabs(w[0])>480 || fabs(w[1])>480 || fabs(w[2])>480) {
    ready=false; stopMotors();
  } else if(c[4]<1300) {
    stopMotors();
    // A low failsafe switch alone must never authorize a restart.
    if(c[2]>=1050 || now-gestureTime>2000000UL) ready=false;
    if(c[2]<1050 && c[3]<1100) {
      ready=true;
      gestureTime=now;
    }
  } else if(c[4]>1700 && ready) {
    ready=false;
    armed=now-gestureTime<=2000000UL && abs(c[3]-1500)<80 && c[2]<1050 && fabs(attitude.roll)<8 && fabs(attitude.pitch)<8;
  } else if(c[4]<=1700) {
    stopMotors();
  }

  if(armed && c[2]>1050) {
    float r=rollPI.step(4*((c[0]-1500)*.04f-attitude.roll)-w[0],dt);
    float p=pitchPI.step(4*((c[1]-1500)*.04f-attitude.pitch)-w[1],dt);
    float y=yawPI.step((c[3]-1500)*.18f-w[2],dt);
    mix(limit(c[2],1100,1700),r,p,y,outputUs);
#if MODE >= 1 && MODE <= 4
    for(int &v:outputUs) v=1000;
    outputUs[MODE-1]=limit(c[2],1080,1150);
#endif
  } else {
    rollPI.sum=pitchPI.sum=yawPI.sum=0;
    for(int &v:outputUs) v=armed?1080:1000;
#if MODE >= 1 && MODE <= 4
    for(int &v:outputUs) v=1000;
#endif
  }
  digitalWrite(LED_BUILTIN,armed);
#if MODE
  pulses();
#elif defined(BENCH_STREAM)
  if(now-lastPrint>=20000UL) {
    lastPrint=now;
    Serial.print(F("B,")); Serial.print(millis());
    Serial.print(','); Serial.print(attitude.roll);
    Serial.print(','); Serial.print(attitude.pitch);
    for(float v:a) { Serial.print(','); Serial.print(v,4); }
    for(float v:w) { Serial.print(','); Serial.print(v); }
    Serial.print(','); Serial.print(dieC);
    Serial.print(',');
    if(voltsPerCount>0) Serial.print(analogRead(A0)*voltsPerCount,3);
    Serial.print(',');
    if(ampsPerCount>0) Serial.print((analogRead(A1)-zeroCurrentCount)*ampsPerCount,3);
    Serial.println();
  }
#else
  if(now-lastPrint>=150000UL) {
    lastPrint=now;
    Serial.print(attitude.roll,1); Serial.print(' ');
    Serial.print(attitude.pitch,1); Serial.print(' ');
    Serial.print(w[2],1);
    if(received) {
      for(int i=0;i<5;i++) { Serial.print(' '); Serial.print(c[i]); }
    } else Serial.print(F(" NO_RX"));
    Serial.print(F(" |"));
    for(int v:outputUs) { Serial.print(' '); Serial.print(v); }
    Serial.println();
  }
#endif
}
