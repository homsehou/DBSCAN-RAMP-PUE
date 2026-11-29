# 0043SAM, dry mid Jul-mid Sep 2026: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=731, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.655, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[420, 1395])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=32.0, t_12=45, r_c1=0, cw11=[420, 450], cw12=[1290, 1395])
    app.specific_cycle(2, p_21=7500, t_21=8, p_22=32.0, t_22=19, r_c2=0, cw21=[450, 1050], cw22=[1230, 1290])
    app.specific_cycle(3, p_31=7500, t_31=8, p_32=32.0, t_32=4, r_c3=0, cw31=[1050, 1230])
