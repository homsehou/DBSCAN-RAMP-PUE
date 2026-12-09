# 0097SAM, 2026-09 01-15: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=1, func_time=664, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[435, 1305])
    app.specific_cycle(1, p_11=7350, t_11=5, p_12=8.0, t_12=51, r_c1=0, cw11=[435, 510], cw12=[1245, 1305])
    app.specific_cycle(2, p_21=7350, t_21=10, p_22=8.0, t_22=12, r_c2=0, cw21=[765, 855], cw22=[960, 1245])
    app.specific_cycle(3, p_31=7350, t_31=7, p_32=8.0, t_32=55, r_c3=0, cw31=[510, 765], cw32=[855, 960])
