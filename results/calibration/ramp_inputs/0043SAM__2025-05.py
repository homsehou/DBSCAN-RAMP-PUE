# 0043SAM, 2025-05: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=2, func_time=540, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.345, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[435, 795], window_2=[855, 1230])
    app.specific_cycle(1, p_11=7500, t_11=3, p_12=32.0, t_12=11, r_c1=0, cw11=[765, 795], cw12=[855, 1050])
    app.specific_cycle(2, p_21=7500, t_21=4, p_22=32.0, t_22=11, r_c2=0, cw21=[435, 690], cw22=[1140, 1230])
    app.specific_cycle(3, p_31=7500, t_31=11, p_32=32.0, t_32=15, r_c3=0, cw31=[690, 765], cw32=[1050, 1140])
