# 0035SAM, rainy Apr-mid Jul 2026 | since 2025-11-01: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1440, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=2.3, t_12=999, r_c1=0, cw11=[405, 795])
    app.specific_cycle(2, p_21=276, t_21=1, p_22=2.3, t_22=51, r_c2=0, cw21=[345, 405], cw22=[795, 1245])
    app.specific_cycle(3, p_31=276, t_31=3, p_32=2.3, t_32=17, r_c3=0, cw31=[0, 345], cw32=[1245, 1440])
