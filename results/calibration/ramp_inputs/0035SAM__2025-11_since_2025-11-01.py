# 0035SAM, 2025-11 | since 2025-11-01: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1155, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.600, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 375], window_2=[645, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=4.1, t_12=999, r_c1=0, cw11=[645, 1110])
    app.specific_cycle(2, p_21=276, t_21=1, p_22=4.1, t_22=22, r_c2=0, cw21=[180, 375], cw22=[1110, 1440])
    app.specific_cycle(3, p_31=276, t_31=3, p_32=4.1, t_32=35, r_c3=0, cw31=[0, 180])
