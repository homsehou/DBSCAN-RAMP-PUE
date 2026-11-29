# 0243SAM, 2026-01: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=2, func_time=1080, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=1800, t_11=2, p_12=6.0, t_12=20, r_c1=0, cw11=[825, 1065])
    app.specific_cycle(2, p_21=1800, t_21=1, p_22=6.0, t_22=999, r_c2=0, cw21=[0, 345], cw22=[1185, 1440])
    app.specific_cycle(3, p_31=1800, t_31=1, p_32=6.0, t_32=39, r_c3=0, cw31=[345, 825], cw32=[1065, 1185])
