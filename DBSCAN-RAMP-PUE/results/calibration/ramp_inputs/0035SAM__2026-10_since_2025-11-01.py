# 0035SAM, 2026-10 | since 2025-11-01: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=3, func_time=990, func_cycle=30,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 420], window_2=[750, 1050], window_3=[1170, 1440])
    app.specific_cycle(1, p_11=276, t_11=3, p_12=4.7, t_12=39, r_c1=0, cw11=[1185, 1320])
    app.specific_cycle(2, p_21=276, t_21=1, p_22=4.7, t_22=999, r_c2=0, cw21=[750, 1050], cw22=[1170, 1185])
    app.specific_cycle(3, p_31=276, t_31=1, p_32=4.7, t_32=80, r_c3=0, cw31=[0, 420], cw32=[1320, 1440])
