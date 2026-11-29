# 0243SAM, rainy Apr-mid Jul 2026: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=2, func_time=956, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[90, 990], window_2=[1020, 1440])
    app.specific_cycle(1, p_11=1800, t_11=1, p_12=5.7, t_12=999, r_c1=0, cw11=[135, 570], cw12=[1065, 1440])
    app.specific_cycle(2, p_21=1800, t_21=1, p_22=5.7, t_22=108, r_c2=0, cw21=[90, 135], cw22=[570, 990])
    app.specific_cycle(3, p_31=1800, t_31=9, p_32=5.7, t_32=259, r_c3=0, cw31=[1020, 1065])
