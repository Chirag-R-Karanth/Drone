// ANSYS Fluent geometry handoff: 2-D projected planform proxy.
// Units: mm. A 10-mm extrusion creates a thin fluid volume for inspection.
// No rotor disks, motor rotation, holes or 3D aerodynamic claims.
$fn=96;
module planform(){
    union(){
        square([136,136],center=true);
        for(a=[45:90:315]) rotate(a){
            translate([30,-10]) square([195,20]);
            translate([225,0]) circle(d=40);
        }
    }
}
module fluid_section(){
    difference(){
        translate([-450,-400]) square([1200,800]);
        planform();
    }
}
linear_extrude(height=10) fluid_section();
