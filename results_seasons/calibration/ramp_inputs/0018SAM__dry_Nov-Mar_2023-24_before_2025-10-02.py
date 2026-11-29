# 0018SAM, dry Nov-Mar 2023-24 | before 2025-10-02: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1350, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.364, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 1050], window_2=[1125, 1440])
    app.specific_cycle(1, p_11=276, t_11=2, p_12=10.0, t_12=23, r_c1=0, cw11=[0, 555], cw12=[930, 1050])
    app.specific_cycle(2, p_21=276, t_21=5, p_22=10.0, t_22=26, r_c2=0, cw21=[555, 780], cw22=[1125, 1440])
    app.specific_cycle(3, p_31=276, t_31=11, p_32=10.0, t_32=5, r_c3=0, cw31=[780, 930])
