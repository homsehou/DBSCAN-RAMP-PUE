# 0017SAM, 2024-12 | before 2025-09-25: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1185, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.613, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 435], window_2=[690, 1440])
    app.specific_cycle(1, p_11=276, t_11=8, p_12=7.2, t_12=51, r_c1=0, cw11=[0, 150], cw12=[990, 1440])
    app.specific_cycle(2, p_21=276, t_21=1, p_22=7.2, t_22=580, r_c2=0, cw21=[225, 435], cw22=[690, 855])
    app.specific_cycle(3, p_31=276, t_31=2, p_32=7.2, t_32=31, r_c3=0, cw31=[150, 225], cw32=[855, 990])
