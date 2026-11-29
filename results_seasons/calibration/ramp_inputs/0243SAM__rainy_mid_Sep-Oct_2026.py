# 0243SAM, rainy mid Sep-Oct 2026: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=2, func_time=518, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.600, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[315, 1005], window_2=[1020, 1065])
    app.specific_cycle(1, p_11=1800, t_11=10, p_12=6.0, t_12=260, r_c1=0, cw11=[1020, 1065])
    app.specific_cycle(2, p_21=1800, t_21=1, p_22=6.0, t_22=999, r_c2=0, cw21=[315, 600], cw22=[825, 915])
    app.specific_cycle(3, p_31=1800, t_31=1, p_32=6.0, t_32=46, r_c3=0, cw31=[600, 825], cw32=[915, 1005])
