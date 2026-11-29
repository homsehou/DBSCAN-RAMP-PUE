# 0242SAM, 2026-10: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1365, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 810], window_2=[870, 1440])
    app.specific_cycle(1, p_11=276, t_11=3, p_12=2.4, t_12=24, r_c1=0, cw11=[0, 675], cw12=[1320, 1440])
    app.specific_cycle(2, p_21=276, t_21=11, p_22=2.4, t_22=8, r_c2=0, cw21=[1140, 1320])
    app.specific_cycle(3, p_31=276, t_31=1, p_32=2.4, t_32=946, r_c3=0, cw31=[675, 810], cw32=[870, 1140])
