function [next,out]=quad_core(t,x)
% Near-level rotational plant. Units are degrees, seconds and microseconds.
dt=.005;
clip=@(v,b) max(-b,min(b,v));
angle=x(1:2); rate=x(3:5); est=x(6:7);
% State layout uses roll and pitch integrals plus yaw integral at index 10.
integ=x(8:10);
motor=x(11:14);
cmd=[12*(t>=1 && t<3); -8*(t>=4 && t<6)];
acc=[sind(angle(2)); sind(angle(1))*cosd(angle(2)); cosd(angle(1))*cosd(angle(2))];
acc=acc+.006*[sin(41*t);cos(37*t);sin(28*t)]+[0;0;.6*(t>2 && t<2.3)];
w=rate+[.3;-.15;.05];
sr=sind(est(1)); cr=cosd(est(1));
pred=est+dt*[w(1)+(sr*w(2)+cr*w(3))*tand(est(2));cr*w(2)-sr*w(3)];
if norm(acc)>.9 && norm(acc)<1.1
    grav=[atan2d(acc(2),acc(3));atan2d(acc(1),hypot(acc(2),acc(3)))];
    pred=pred+dt/(.45+dt)*(grav-pred);
end
err=[4*(cmd-pred);0]-w;
integ=clip(integ+.25*err*dt,35);
ctrl=clip(.75*err+integ,180);
M=[1 1 -1;-1 1 1;-1 -1 -1;1 -1 1];
pulse=fix(max(1080,min(1900,1400+M*ctrl)));
motor=motor+dt/.045*(pulse-motor);
torque=(M'*(motor-1400))/4;
rate=rate+dt*([18;18;6].*torque-1.2*rate);
next=[angle+dt*rate(1:2);rate;pred;integ;motor];
out=[t;cmd;angle;pred;rate(3);pulse];
end
