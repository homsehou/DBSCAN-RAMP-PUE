# 0154GBO, 2025-11: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=3, func_time=472, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[375, 705], window_2=[750, 870], window_3=[885, 1170])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=12.0, t_12=41, r_c1=0, cw11=[540, 705], cw12=[885, 1005])
    app.specific_cycle(2, p_21=7500, t_21=5, p_22=12.0, t_22=142, r_c2=0, cw21=[1005, 1170])
    app.specific_cycle(3, p_31=7500, t_31=1, p_32=12.0, t_32=999, r_c3=0, cw31=[375, 540], cw32=[750, 870])
