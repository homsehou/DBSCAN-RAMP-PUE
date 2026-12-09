# 0035SAM, 2026-02 | since 2025-11-01: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=3, func_time=979, func_cycle=30,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.632, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 420], window_2=[510, 735], window_3=[780, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=5.5, t_12=999, r_c1=0, cw11=[510, 735], cw12=[780, 1050])
    app.specific_cycle(2, p_21=276, t_21=1, p_22=5.5, t_22=24, r_c2=0, cw21=[390, 420], cw22=[1050, 1275])
    app.specific_cycle(3, p_31=276, t_31=3, p_32=5.5, t_32=25, r_c3=0, cw31=[0, 390], cw32=[1275, 1440])
