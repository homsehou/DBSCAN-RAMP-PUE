# 0157GBO, 2025-10: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1035, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 435], window_2=[510, 1440])
    app.specific_cycle(1, p_11=276, t_11=3, p_12=6.0, t_12=30, r_c1=0, cw11=[375, 435], cw12=[510, 1200])
    app.specific_cycle(2, p_21=276, t_21=11, p_22=6.0, t_22=1, r_c2=0, cw21=[360, 375], cw22=[1200, 1350])
    app.specific_cycle(3, p_31=276, t_31=11, p_32=6.0, t_32=5, r_c3=0, cw31=[0, 360], cw32=[1350, 1440])
