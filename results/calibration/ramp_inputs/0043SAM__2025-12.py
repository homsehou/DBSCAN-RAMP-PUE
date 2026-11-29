# 0043SAM, 2025-12: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=630, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[450, 1290])
    app.specific_cycle(1, p_11=7500, t_11=3, p_12=32.0, t_12=50, r_c1=0, cw11=[810, 960], cw12=[1215, 1290])
    app.specific_cycle(2, p_21=7500, t_21=9, p_22=32.0, t_22=50, r_c2=0, cw21=[675, 810], cw22=[960, 1110])
    app.specific_cycle(3, p_31=7500, t_31=9, p_32=32.0, t_32=15, r_c3=0, cw31=[450, 675], cw32=[1110, 1215])
