# 0097SAM, dry mid Jul-mid Sep 2025: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=2, func_time=619, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[420, 720], window_2=[750, 1305])
    app.specific_cycle(1, p_11=7350, t_11=7, p_12=8.0, t_12=56, r_c1=0, cw11=[750, 915], cw12=[990, 1005])
    app.specific_cycle(2, p_21=7350, t_21=6, p_22=8.0, t_22=55, r_c2=0, cw21=[420, 720], cw22=[1260, 1305])
    app.specific_cycle(3, p_31=7350, t_31=10, p_32=8.0, t_32=15, r_c3=0, cw31=[915, 990], cw32=[1005, 1260])
