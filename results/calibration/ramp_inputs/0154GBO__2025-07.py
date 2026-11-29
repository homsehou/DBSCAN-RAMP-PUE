# 0154GBO, 2025-07: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=2, func_time=930, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[450, 810], window_2=[870, 1440])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=12.0, t_12=999, r_c1=0, cw11=[870, 930], cw12=[1230, 1440])
    app.specific_cycle(2, p_21=7500, t_21=7, p_22=12.0, t_22=73, r_c2=0, cw21=[960, 1230])
    app.specific_cycle(3, p_31=7500, t_31=1, p_32=12.0, t_32=31, r_c3=0, cw31=[450, 810], cw32=[930, 960])
