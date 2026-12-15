// Dimensions in mm. Set part to select one component for export.
part="assembly";
$fn=32;
motorRadius=225;
mountX=16;
mountY=19;
module bore(x,y,d=3.5,h=40) {
    translate([x,y,-1]) cylinder(d=d,h=h);
}
module blank(w,d,h) {
    translate([-w/2,-d/2,0]) cube([w,d,h]);
}
module arm(){
    difference(){
        union(){
            translate([30,-10,0]) cube([motorRadius-30,20,12]);
            translate([motorRadius,0,0]) cylinder(d=40,h=12);
        }
        for(r=[38,55]) bore(r,0);
        bore(motorRadius,0,10);
        for(s=[-1,1]){
            bore(motorRadius+s*mountX/2,0);
            bore(motorRadius,s*mountY/2);
        }
    }
}
module plate(){
    difference(){
        blank(136,136,3);
        for(a=[45:90:315]) rotate([0,0,a])
            for(r=[38,55]) bore(r,0);
        for(x=[-1,1],y=[-1,1]){
            bore(x*50,y*50);
            bore(x*58,y*25);
            translate([x*29,y*51,-1]) blank(15,4,6);
        }
        bore(0,0,22);
    }
}
module skid(){
    difference(){
        translate([0,0,55]) blank(12,70,5);
        for(y=[-25,25]) bore(0,y,3.5,65);
    }
    for(y=[-16,16]) translate([0,y,4]) blank(12,6,52);
    blank(12,105,5);
}
module cover(){
    difference(){
        blank(110,110,42);
        translate([0,0,-1]) blank(104,104,40);
        for(x=[-50,50],y=[-50,50]) bore(x,y,3.5,50);
        translate([-53,0,16]) blank(12,48,25);
        for(y=[-30:10:30]) translate([0,y,37]) blank(74,4,8);
        for(y=[-53,53]) translate([0,y,-1]) blank(38,10,18);
    }
}
module assembly(){
    color("dimgray") plate();
    color("gray") translate([0,0,15]) plate();
    for(a=[45:90:315]) rotate([0,0,a]){
        color(a<180?"orange":"teal") translate([0,0,3]) arm();
        color("gray") translate([motorRadius,0,15]) cylinder(d=28,h=26);
    }
    for(x=[-58,58]) translate([x,0,-60]) skid();
    color("royalblue") translate([0,0,23]) blank(69,54,20);
    color([.25,.6,.7,.55]) translate([0,0,18]) cover();
}
if(part=="arm") arm();
else if(part=="plate") plate();
else if(part=="skid") skid();
else if(part=="cover") cover();
else assembly();
