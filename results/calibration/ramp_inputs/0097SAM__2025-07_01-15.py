# 0097SAM, 2025-07 01-15: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=3, func_time=529, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[375, 645], window_2=[735, 795], window_3=[975, 1380])
    app.specific_cycle(1, p_11=7350, t_11=5, p_12=8.0, t_12=28, r_c1=0, cw11=[735, 795], cw12=[1050, 1140])
    app.specific_cycle(2, p_21=7350, t_21=3, p_22=8.0, t_22=30, r_c2=0, cw21=[375, 645], cw22=[1290, 1380])
    app.specific_cycle(3, p_31=7350, t_31=9, p_32=8.0, t_32=9, r_c3=0, cw31=[975, 1050], cw32=[1140, 1290])
