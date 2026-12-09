# 0243SAM, 2026-08: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=1, func_time=709, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[285, 1305])
    app.specific_cycle(1, p_11=1800, t_11=1, p_12=2.2, t_12=999, r_c1=0, cw11=[360, 720], cw12=[1170, 1305])
    app.specific_cycle(2, p_21=1800, t_21=1, p_22=2.2, t_22=293, r_c2=0, cw21=[285, 360], cw22=[795, 1170])
    app.specific_cycle(3, p_31=1800, t_31=1, p_32=2.2, t_32=2, r_c3=0, cw31=[720, 795])
