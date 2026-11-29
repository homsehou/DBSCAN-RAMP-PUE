# 0017SAM, 2024-04 | before 2025-09-25: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1410, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.759, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 720], window_2=[735, 1440])
    app.specific_cycle(1, p_11=276, t_11=8, p_12=1.0, t_12=48, r_c1=0, cw11=[1260, 1440])
    app.specific_cycle(2, p_21=276, t_21=2, p_22=1.0, t_22=15, r_c2=0, cw21=[0, 420], cw22=[930, 1260])
    app.specific_cycle(3, p_31=276, t_31=1, p_32=1.0, t_32=999, r_c3=0, cw31=[420, 720], cw32=[735, 930])
