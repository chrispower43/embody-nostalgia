%% Runs all the relevant files

%Note: If this is the first time you're running this project, you should
%run setup_python_env.m first

% %if it's your first time running these, you may throw an error. Refer to
% %README on how to fix

preprocessing

pyrunfile("python_scripts/analyse_ratings.py")
pyrunfile("python_scripts/generate_demographics.py")
pyrunfile("python_scripts/generate_completion_time_stats.py")
pyrunfile("python_scripts/analyse_individual_differences.py")

zero_ttest
nostalgia_over_control_ttest
control_over_nostalgia_ttest %reported in supplements

%Arg includes all/ 
zero_ttest(1)
nostalgia_over_control_ttest(1)
control_over_nostalgia_ttest(1) %reported in supplements

regression

exploratory

KFoldCV_LDA
LOCO_LDA
