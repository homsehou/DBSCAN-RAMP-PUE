# 0018SAM, dry Nov-Mar 2024-25 | before 2025-10-02: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1440, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.444, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=10.0, t_12=38, r_c1=0, cw11=[375, 780], cw12=[1005, 1110])
    app.specific_cycle(2, p_21=276, t_21=3, p_22=10.0, t_22=24, r_c2=0, cw21=[75, 375], cw22=[1110, 1440])
    app.specific_cycle(3, p_31=276, t_31=9, p_32=10.0, t_32=19, r_c3=0, cw31=[0, 75], cw32=[780, 1005])
