# 0242SAM, 2026-09 16-30: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1185, func_cycle=30,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.857, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 450], window_2=[690, 1440])
    app.specific_cycle(1, p_11=276, t_11=4, p_12=6.0, t_12=24, r_c1=0, cw11=[0, 450], cw12=[690, 1095])
    app.specific_cycle(2, p_21=276, t_21=11, p_22=6.0, t_22=3, r_c2=0, cw21=[1230, 1320])
    app.specific_cycle(3, p_31=276, t_31=4, p_32=6.0, t_32=23, r_c3=0, cw31=[1095, 1230], cw32=[1320, 1440])
