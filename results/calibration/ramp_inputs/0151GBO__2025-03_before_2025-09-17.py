# 0151GBO, 2025-03 | before 2025-09-17: cold_chain, nameplate 220 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=220,
        num_windows=2, func_time=1440, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=220, t_11=19, p_12=10.0, t_12=10, r_c1=0, cw11=[0, 630])
    app.specific_cycle(2, p_21=220, t_21=14, p_22=10.0, t_22=15, r_c2=0, cw21=[630, 975], cw22=[1065, 1380])
    app.specific_cycle(3, p_31=220, t_31=19, p_32=10.0, t_32=1, r_c3=0, cw31=[975, 1065], cw32=[1380, 1440])
