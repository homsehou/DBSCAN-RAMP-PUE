# 0243SAM, 2026-10: tailoring, nameplate 1800 W.


def declare(user):
    app = user.add_appliance(name="tailoring", number=1, power=1800,
        num_windows=2, func_time=720, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.500, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[315, 690], window_2=[870, 1440])
    app.specific_cycle(1, p_11=1800, t_11=2, p_12=6.0, t_12=60, r_c1=0, cw11=[600, 690], cw12=[885, 975])
    app.specific_cycle(2, p_21=1800, t_21=1, p_22=6.0, t_22=999, r_c2=0, cw21=[315, 600], cw22=[975, 1440])
    app.specific_cycle(3, p_31=1800, t_31=9, p_32=6.0, t_32=14, r_c3=0, cw31=[870, 885])
