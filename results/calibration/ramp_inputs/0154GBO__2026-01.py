# 0154GBO, 2026-01: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=3, func_time=652, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[345, 780], window_2=[840, 1035], window_3=[1050, 1305])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=12.0, t_12=38, r_c1=0, cw11=[345, 600], cw12=[1170, 1305])
    app.specific_cycle(2, p_21=7500, t_21=1, p_22=12.0, t_22=13, r_c2=0, cw21=[600, 780], cw22=[840, 990])
    app.specific_cycle(3, p_31=7500, t_31=6, p_32=12.0, t_32=20, r_c3=0, cw31=[990, 1035], cw32=[1050, 1170])
