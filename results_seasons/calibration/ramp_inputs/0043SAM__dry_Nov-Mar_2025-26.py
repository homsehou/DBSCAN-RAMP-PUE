# 0043SAM, dry Nov-Mar 2025-26: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=930, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.619, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[405, 1335])
    app.specific_cycle(1, p_11=7500, t_11=2, p_12=32.0, t_12=25, r_c1=0, cw11=[405, 450], cw12=[1230, 1335])
    app.specific_cycle(2, p_21=7500, t_21=5, p_22=32.0, t_22=25, r_c2=0, cw21=[450, 495], cw22=[660, 945])
    app.specific_cycle(3, p_31=7500, t_31=10, p_32=32.0, t_32=12, r_c3=0, cw31=[495, 660], cw32=[945, 1230])
