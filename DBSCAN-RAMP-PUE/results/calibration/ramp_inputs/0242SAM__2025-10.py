# 0242SAM, 2025-10: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=1, func_time=1320, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 1320])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=6.0, t_12=19, r_c1=0, cw11=[0, 405], cw12=[675, 1095])
    app.specific_cycle(2, p_21=276, t_21=10, p_22=6.0, t_22=13, r_c2=0, cw21=[405, 675], cw22=[1245, 1320])
    app.specific_cycle(3, p_31=276, t_31=10, p_32=6.0, t_32=3, r_c3=0, cw31=[1095, 1245])
