#pragma once
#include <math.h>

// Body directions: right side down, nose up, nose right.
struct Fusion {
  float roll=0, pitch=0;
  void update(float x,float y,float z,float r,float p,float yaw,float dt) {
    // Body rates to Euler rates, valid within the tilt cutoff.
    float sr=sin(roll*0.01745329f), cr=cos(roll*0.01745329f);
    roll += dt*(r + (sr*p+cr*yaw)*tan(pitch*0.01745329f));
    pitch += dt*(cr*p-sr*yaw);
    float g2=x*x+y*y+z*z;
    if (g2>0.81f && g2<1.21f) {
      float k=dt/(0.45f+dt);
      roll += k*(57.29578f*atan2(y,z)-roll);
      pitch += k*(57.29578f*atan2(x,sqrt(y*y+z*z))-pitch);
    }
  }
};

inline float limit(float v,float lo,float hi) {
  return v<lo?lo:(v>hi?hi:v);
}

struct RatePI {
  float sum=0;
  float step(float error,float dt) {
    sum=limit(sum+0.25f*error*dt,-35,35);
    return limit(0.75f*error+sum,-180,180);
  }
};

// Front left CW, front right CCW, rear right CW, rear left CCW.
inline void mix(int base,float r,float p,float y,int *out) {
  float d[]={r+p-y,-r+p+y,-r-p-y,r-p+y};
  for(int i=0;i<4;i++) out[i]=(int)limit(base+d[i],1080,1900);
}

struct Radio {
  unsigned char buf[32], n=0;
  int ch[5]={};
  bool feed(unsigned char b) {
    if(!n && b!=32) return false;
    if(n==1 && b!=0x40) { n=(b==32); return false; }
    buf[n++]=b;
    if(n!=32) return false;
    n=0;
    unsigned int check=65535;
    for(int i=0;i<30;i++) check-=buf[i];
    if(check!=(buf[30]+256u*buf[31])) return false;
    int temp[5];
    for(int i=0;i<5;i++) {
      temp[i]=buf[2+i*2]+256u*buf[3+i*2];
      if(temp[i]<950 || temp[i]>2050) return false;
    }
    for(int i=0;i<5;i++) ch[i]=temp[i];
    return true;
  }
};
