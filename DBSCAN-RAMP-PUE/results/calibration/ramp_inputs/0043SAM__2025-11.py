# 0043SAM, 2025-11: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=2, func_time=825, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.600, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[450, 780], window_2=[810, 1305])
    app.specific_cycle(1, p_11=7500, t_11=4, p_12=32.0, t_12=12, r_c1=0, cw11=[450, 585], cw12=[810, 960])
    app.specific_cycle(2, p_21=7500, t_21=11, p_22=32.0, t_22=31, r_c2=0, cw21=[585, 705], cw22=[960, 1125])
    app.specific_cycle(3, p_31=7500, t_31=3, p_32=32.0, t_32=14, r_c3=0, cw31=[705, 780], cw32=[1125, 1305])
