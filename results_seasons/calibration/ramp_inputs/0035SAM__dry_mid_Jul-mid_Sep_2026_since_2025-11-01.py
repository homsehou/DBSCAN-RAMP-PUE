# 0035SAM, dry mid Jul-mid Sep 2026 | since 2025-11-01: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1350, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.649, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 960], window_2=[1050, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=1.4, t_12=999, r_c1=0, cw11=[360, 960], cw12=[1050, 1230])
    app.specific_cycle(2, p_21=276, t_21=2, p_22=1.4, t_22=22, r_c2=0, cw21=[0, 90], cw22=[1350, 1440])
    app.specific_cycle(3, p_31=276, t_31=1, p_32=1.4, t_32=20, r_c3=0, cw31=[90, 360], cw32=[1230, 1350])
