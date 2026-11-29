# 0043SAM, 2025-09 01-15: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=596, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[435, 1230])
    app.specific_cycle(1, p_11=7500, t_11=13, p_12=32.0, t_12=15, r_c1=0, cw11=[1005, 1125], cw12=[1140, 1170])
    app.specific_cycle(2, p_21=7500, t_21=6, p_22=32.0, t_22=10, r_c2=0, cw21=[435, 705], cw22=[1125, 1140])
    app.specific_cycle(3, p_31=7500, t_31=4, p_32=32.0, t_32=12, r_c3=0, cw31=[705, 1005], cw32=[1170, 1230])
