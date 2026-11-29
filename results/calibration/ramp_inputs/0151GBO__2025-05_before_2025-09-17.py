# 0151GBO, 2025-05 | before 2025-09-17: cold_chain, nameplate 220 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=220,
        num_windows=2, func_time=1080, func_cycle=60,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=220, t_11=1, p_12=4.8, t_12=336, r_c1=0, cw11=[1035, 1290])
    app.specific_cycle(2, p_21=220, t_21=11, p_22=4.8, t_22=3, r_c2=0, cw21=[855, 1035], cw22=[1290, 1365])
    app.specific_cycle(3, p_31=220, t_31=11, p_32=4.8, t_32=2, r_c3=0, cw31=[0, 855], cw32=[1365, 1440])
