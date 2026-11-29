# 0243SAM, 2026-09 16-30: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=1, func_time=735, func_cycle=30,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.846, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[705, 1440])
    app.specific_cycle(1, p_11=1800, t_11=1, p_12=0.0, t_12=999, r_c1=0, cw11=[810, 870], cw12=[1005, 1440])
    app.specific_cycle(2, p_21=1800, t_21=10, p_22=0.0, t_22=91, r_c2=0, cw21=[705, 810], cw22=[960, 1005])
    app.specific_cycle(3, p_31=1800, t_31=1, p_32=0.0, t_32=575, r_c3=0, cw31=[870, 960])
