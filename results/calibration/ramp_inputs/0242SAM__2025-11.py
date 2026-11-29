# 0242SAM, 2025-11: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1065, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 660], window_2=[1020, 1440])
    app.specific_cycle(1, p_11=276, t_11=2, p_12=6.0, t_12=17, r_c1=0, cw11=[420, 660], cw12=[1020, 1095])
    app.specific_cycle(2, p_21=276, t_21=4, p_22=6.0, t_22=12, r_c2=0, cw21=[15, 420], cw22=[1335, 1440])
    app.specific_cycle(3, p_31=276, t_31=10, p_32=6.0, t_32=12, r_c3=0, cw31=[0, 15], cw32=[1095, 1335])
