# 0097SAM, 2025-08: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=2, func_time=630, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[420, 720], window_2=[750, 1290])
    app.specific_cycle(1, p_11=7350, t_11=6, p_12=8.0, t_12=54, r_c1=0, cw11=[420, 720], cw12=[750, 780])
    app.specific_cycle(2, p_21=7350, t_21=12, p_22=8.0, t_22=17, r_c2=0, cw21=[1050, 1245])
    app.specific_cycle(3, p_31=7350, t_31=7, p_32=8.0, t_32=56, r_c3=0, cw31=[780, 1050], cw32=[1245, 1290])
