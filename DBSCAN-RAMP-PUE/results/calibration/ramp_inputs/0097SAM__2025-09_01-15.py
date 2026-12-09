# 0097SAM, 2025-09 01-15: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=3, func_time=585, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[435, 645], window_2=[690, 990], window_3=[1020, 1275])
    app.specific_cycle(1, p_11=7350, t_11=2, p_12=8.0, t_12=10, r_c1=0, cw11=[690, 870], cw12=[975, 990])
    app.specific_cycle(2, p_21=7350, t_21=3, p_22=8.0, t_22=15, r_c2=0, cw21=[435, 645], cw22=[1080, 1275])
    app.specific_cycle(3, p_31=7350, t_31=8, p_32=8.0, t_32=26, r_c3=0, cw31=[870, 975], cw32=[1020, 1080])
