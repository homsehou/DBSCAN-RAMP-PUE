# 0097SAM, dry mid Jul-mid Sep 2026: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=1, func_time=870, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.939, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[435, 1320])
    app.specific_cycle(1, p_11=7350, t_11=10, p_12=8.0, t_12=39, r_c1=0, cw11=[780, 825], cw12=[960, 1260])
    app.specific_cycle(2, p_21=7350, t_21=2, p_22=8.0, t_22=17, r_c2=0, cw21=[630, 780], cw22=[1260, 1320])
    app.specific_cycle(3, p_31=7350, t_31=3, p_32=8.0, t_32=13, r_c3=0, cw31=[435, 630], cw32=[825, 960])
