% Roll plant, input differential thrust (N), output angle (rad).
% Requires Control System Toolbox.
I=.023; drag=.025; tau=.045; arm=.225/sqrt(2);
A=[0 1 0; 0 -drag/I 4*arm/I; 0 0 -1/tau];
B=[0;0;1/tau];
plant=ss(A,B,[1 0 0],0);
G=tf(plant)
C=pid(.38,.04,.12,.02);
loop=C*G;
closed=feedback(loop,1);
disp(pole(closed))
assert(isstable(closed))
figure; step(closed,8); grid on
figure; margin(loop); grid on
figure; rlocus(loop); grid on
