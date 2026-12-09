# 0043SAM, 2025-08: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=596, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.444, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[450, 1230])
    app.specific_cycle(1, p_11=7500, t_11=12, p_12=32.0, t_12=16, r_c1=0, cw11=[480, 795], cw12=[975, 1020])
    app.specific_cycle(2, p_21=7500, t_21=11, p_22=32.0, t_22=50, r_c2=0, cw21=[450, 480], cw22=[795, 855])
    app.specific_cycle(3, p_31=7500, t_31=12, p_32=32.0, t_32=7, r_c3=0, cw31=[855, 975], cw32=[1020, 1230])
