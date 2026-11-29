# 0157GBO, 2025-11: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=878, func_cycle=60,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 450], window_2=[720, 1440])
    app.specific_cycle(1, p_11=276, t_11=3, p_12=6.0, t_12=14, r_c1=0, cw11=[390, 450], cw12=[720, 1110])
    app.specific_cycle(2, p_21=276, t_21=19, p_22=6.0, t_22=1, r_c2=0, cw21=[345, 390], cw22=[1110, 1275])
    app.specific_cycle(3, p_31=276, t_31=12, p_32=6.0, t_32=3, r_c3=0, cw31=[0, 345], cw32=[1275, 1440])
