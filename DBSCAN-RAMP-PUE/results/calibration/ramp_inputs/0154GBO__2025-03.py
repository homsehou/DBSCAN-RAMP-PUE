# 0154GBO, 2025-03: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=3, func_time=735, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[435, 720], window_2=[765, 975], window_3=[990, 1245])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=12.0, t_12=9, r_c1=0, cw11=[435, 660], cw12=[765, 900])
    app.specific_cycle(2, p_21=7500, t_21=2, p_22=12.0, t_22=15, r_c2=0, cw21=[900, 975], cw22=[1140, 1245])
    app.specific_cycle(3, p_31=7500, t_31=6, p_32=12.0, t_32=30, r_c3=0, cw31=[660, 720], cw32=[990, 1140])
