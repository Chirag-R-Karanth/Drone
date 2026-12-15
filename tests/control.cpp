#include "../Quad/Control.h"
#include <stdint.h>
#define CHECK(x) if(!(x)) return __LINE__
int main() {
  Fusion f;
  f.update(0,0,2,20,0,0,.005f);
  CHECK(fabs(f.roll-.1f)<.001f);
  for(int i=0;i<600;i++) f.update(0,.5f,.8660254f,0,0,0,.005f);
  CHECK(fabs(f.roll-30)<.1f);
  for(int i=0;i<600;i++) f.update(-.5f,0,.8660254f,0,0,0,.005f);
  CHECK(fabs(f.pitch+30)<.1f && fabs(f.roll)<.1f);
  int m[4];
  mix(1400,-50,0,0,m);
  CHECK(m[1]>m[0] && m[2]>m[3]);
  mix(1400,0,-50,0,m);
  CHECK(m[2]>m[1] && m[3]>m[0]);
  mix(1400,0,0,50,m);
  CHECK(m[1]>m[0] && m[3]>m[2]);
  Radio rx;
  unsigned char frame[32]={32,64};
  for(int i=0;i<14;i++){frame[2+i*2]=220;frame[3+i*2]=5;}
  unsigned int sum=65535;
  for(int i=0;i<30;i++) sum-=frame[i];
  frame[30]=sum&255; frame[31]=sum>>8;
  bool valid=false;
  for(auto b:frame) valid=rx.feed(b);
  CHECK(valid && rx.ch[4]==1500);
  frame[2]++;
  for(auto b:frame) valid=rx.feed(b);
  CHECK(!valid && rx.ch[0]==1500);
  return 0;
}
