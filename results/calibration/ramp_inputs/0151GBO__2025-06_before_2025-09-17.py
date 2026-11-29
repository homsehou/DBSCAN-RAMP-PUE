# 0151GBO, 2025-06 | before 2025-09-17: cold_chain, nameplate 220 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=220,
        num_windows=2, func_time=1215, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 960], window_2=[1185, 1440])
    app.specific_cycle(1, p_11=220, t_11=3, p_12=7.1, t_12=30, r_c1=0, cw11=[375, 450], cw12=[630, 960])
    app.specific_cycle(2, p_21=220, t_21=9, p_22=7.1, t_22=13, r_c2=0, cw21=[450, 630])
    app.specific_cycle(3, p_31=220, t_31=1, p_32=7.1, t_32=599, r_c3=0, cw31=[0, 375], cw32=[1185, 1440])
