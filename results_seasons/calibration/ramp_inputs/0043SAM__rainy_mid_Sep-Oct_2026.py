# 0043SAM, rainy mid Sep-Oct 2026: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=855, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.795, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[420, 1275])
    app.specific_cycle(1, p_11=7500, t_11=5, p_12=32.0, t_12=10, r_c1=0, cw11=[450, 1035], cw12=[1200, 1245])
    app.specific_cycle(2, p_21=7500, t_21=2, p_22=32.0, t_22=10, r_c2=0, cw21=[420, 450], cw22=[1245, 1275])
    app.specific_cycle(3, p_31=7500, t_31=9, p_32=32.0, t_32=9, r_c3=0, cw31=[1035, 1200])
