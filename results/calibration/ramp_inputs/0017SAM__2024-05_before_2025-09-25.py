# 0017SAM, 2024-05 | before 2025-09-25: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=1, func_time=1380, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.355, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[45, 1425])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=7.9, t_12=999, r_c1=0, cw11=[555, 885], cw12=[1095, 1110])
    app.specific_cycle(2, p_21=276, t_21=8, p_22=7.9, t_22=18, r_c2=0, cw21=[885, 1095])
    app.specific_cycle(3, p_31=276, t_31=3, p_32=7.9, t_32=14, r_c3=0, cw31=[45, 555], cw32=[1110, 1425])
