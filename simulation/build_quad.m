function build_quad
% Alternative native builder for releases unable to import the MDL file.
name='UnoQuadNative';
if bdIsLoaded(name) || isfile([name '.slx'])
    error('Close or rename the existing UnoQuadNative model first.')
end
new_system(name)
set_param(name,'SolverType','Fixed-step','Solver','FixedStepDiscrete',...
    'FixedStep','0.005','StartTime','0','StopTime','8')
add_block('simulink/User-Defined Functions/S-Function',[name '/Quad'],...
    'FunctionName','quad_step','Position',[60 90 240 150])
add_block('simulink/Sinks/To Workspace',[name '/Log'],...
    'VariableName','flight','SaveFormat','Array','MaxDataPoints','inf',...
    'Position',[360 100 510 140])
add_line(name,'Quad/1','Log/1')
save_system(name)
open_system(name)
end
