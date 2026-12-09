# 0035SAM, dry Nov-Mar 2025-26 | since 2025-11-01: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1350, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.648, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 435], window_2=[525, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=3.6, t_12=999, r_c1=0, cw11=[390, 435], cw12=[525, 1155])
    app.specific_cycle(2, p_21=276, t_21=2, p_22=3.6, t_22=23, r_c2=0, cw21=[300, 390], cw22=[1155, 1395])
    app.specific_cycle(3, p_31=276, t_31=3, p_32=3.6, t_32=24, r_c3=0, cw31=[0, 300], cw32=[1395, 1440])
