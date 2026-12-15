function [sys,x0,str,ts] = quad_step(t,x,~,flag)
% Level-1 discrete MATLAB S-function. No external inputs.
x0=[]; str=[]; ts=[];
switch flag
    case 0
        sizes=simsizes;
        sizes.NumContStates=0;
        sizes.NumDiscStates=14;
        sizes.NumOutputs=12;
        sizes.NumInputs=0;
        sizes.DirFeedthrough=0;
        sizes.NumSampleTimes=1;
        sys=simsizes(sizes);
        x0=[zeros(10,1);1400*ones(4,1)];
        ts=[.005 0];
    case 2
        [sys,~]=quad_core(t,x);
    case 3
        [~,sys]=quad_core(t,x);
    case {1,4,9}
        sys=[];
    otherwise
        error('Unknown S-function flag');
end
end
