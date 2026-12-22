% Replay the fitted 2R2C model independently with base MATLAB.
% Run study.py first, then run this file from the project directory.
series = readtable(fullfile('results','trajectory.csv'),'VariableNamingRule','preserve');
fit = readtable(fullfile('results','2R2C.csv'));
theta = fit.estimate;
air = zeros(height(series),1);
air(1) = 21;
mass = theta(5);
for k = 1:height(series)-1
    flux = (mass-air(k))/theta(2);
    air(k+1) = air(k)+0.5*((series.outdoor_C(k)-air(k))/theta(1)+flux+series.heat_kW(k))/theta(3);
    mass = mass-0.5*flux/theta(4);
end
assert(max(abs(air-series.("2R2C"))) < 1e-5)
idx = 14*48+1:height(series);
fprintf('Held-out RMSE %.4f deg C\n',sqrt(mean((air(idx)-series.observed_C(idx)).^2)))
