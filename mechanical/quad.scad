// Units in mm. Select "assembly", "deck" or "tray".
part="assembly";
$fn=40;
diagonal=450;
prop=254;
boltSquare=70;
deckSize=104;
module slab(w,h,d,r=4){
  hull() for(x=[-1,1],y=[-1,1])
    translate([x*(w/2-r),y*(h/2-r),0]) cylinder(r=r,h=d);
}
module hole(x,y,d){
  translate([x,y,-1]) cylinder(d=d,h=9);
}
module slot(x,y,length,width){
  hull() for(s=[-1,1]) hole(x+s*(length-width)/2,y,width);
}
module deck(){
  difference(){
    slab(deckSize,deckSize,3);
    for(x=[-1,1],y=[-1,1]){
      slot(x*boltSquare/2,y*boltSquare/2,10,3.5);
      slot(x*21,y*32,14,4);
      hole(x*44,y*13,3.5);
    }
    for(y=[-43,43]) slot(0,y,28,6);
  }
}
module tray(){
  difference(){
    slab(44,38,2);
    for(x=[-1,1],y=[-1,1]) hole(16*x,13*y,3.5);
    for(y=[-15,15]) slot(0,y,18,3);
  }
}
module bridge(){ difference(){ slab(96,8,3,2); for(x=[-44,-16,16,44]) hole(x,0,3.5); } }
module assembly(){
  color("#24394b") translate([0,0,-6]) slab(125,125,5);
  for(i=[0:3]) rotate([0,0,45+90*i]){
    color(i<2?"orange":"slategray") translate([35,-10,-10]) cube([diagonal/2-35,20,10]);
    translate([diagonal/2,0,0]){
      color("gray") cylinder(d=28,h=28);
      color([.3,.7,.8,.2]) translate([0,0,30]) cylinder(d=prop,h=1);
    }
  }
  for(x=[-1,1],y=[-1,1]){
    color("silver") translate([x*boltSquare/2,y*boltSquare/2,-1]) cylinder(d=6,h=11);
    color("silver") translate([44*x,13*y,13]) cylinder(d=6,h=28);
  }
  color("teal") translate([0,0,10]) deck();
  color("royalblue") translate([0,0,16]) slab(69,54,15);
  for(y=[-13,13]) color("silver") translate([0,y,41]) bridge();
  color("orange") translate([0,0,44]) tray();
  color("purple") translate([0,0,47]) slab(26,21,4);
}
if(part=="deck") deck();
else if(part=="tray") tray();
else if(part=="bridge") bridge();
else assembly();
