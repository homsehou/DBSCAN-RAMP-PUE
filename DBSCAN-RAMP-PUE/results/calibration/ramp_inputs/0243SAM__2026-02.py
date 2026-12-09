# 0243SAM, 2026-02: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=1, func_time=1046, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 1395])
    app.specific_cycle(1, p_11=1800, t_11=1, p_12=6.0, t_12=999, r_c1=0, cw11=[0, 630], cw12=[1065, 1395])
    app.specific_cycle(2, p_21=1800, t_21=12, p_22=6.0, t_22=4, r_c2=0, cw21=[780, 795])
    app.specific_cycle(3, p_31=1800, t_31=7, p_32=6.0, t_32=53, r_c3=0, cw31=[630, 780], cw32=[795, 1065])
