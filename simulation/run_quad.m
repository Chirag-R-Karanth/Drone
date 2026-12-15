% Run from simulation/ with MATLAB and Simulink installed.
x=[zeros(10,1);1400*ones(4,1)];
reference=zeros(1601,12);
for k=1:1601
    [x,y]=quad_core((k-1)*.005,x);
    reference(k,:)=y.';
end
assert(all(isfinite(reference(:))))
assert(abs(reference(501,4)-12)<2 && abs(reference(1101,5)+8)<2)
load_system('UnoQuad.mdl')
result=sim('UnoQuad','ReturnWorkspaceOutputs','on');
data=result.get('flight');
assert(isequal(size(data),size(reference)))
assert(max(abs(data(:)-reference(:)))<1e-5)
save_system('UnoQuad',fullfile(pwd,'UnoQuad.slx'))
figure
for axisIndex=1:2
    subplot(3,1,axisIndex)
    plot(data(:,1),data(:,axisIndex+[1,3,5]))
    ylabel('Degrees')
    legend('Target','True','Fused')
    grid on
end
subplot(3,1,3)
plot(data(:,1),data(:,9:12))
legend('M1','M2','M3','M4')
ylabel('Pulse (us)')
xlabel('Seconds')
grid on
