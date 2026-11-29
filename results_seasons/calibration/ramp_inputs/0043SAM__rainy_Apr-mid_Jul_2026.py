# 0043SAM, rainy Apr-mid Jul 2026: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=619, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[435, 1260])
    app.specific_cycle(1, p_11=7500, t_11=4, p_12=32.0, t_12=61, r_c1=0, cw11=[825, 900], cw12=[1230, 1260])
    app.specific_cycle(2, p_21=7500, t_21=10, p_22=32.0, t_22=21, r_c2=0, cw21=[435, 600], cw22=[900, 1170])
    app.specific_cycle(3, p_31=7500, t_31=10, p_32=32.0, t_32=22, r_c3=0, cw31=[600, 825], cw32=[1170, 1230])
