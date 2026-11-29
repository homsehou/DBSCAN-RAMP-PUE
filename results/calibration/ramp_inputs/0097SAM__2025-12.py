# 0097SAM, 2025-12: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=1, func_time=855, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[390, 1245])
    app.specific_cycle(1, p_11=7350, t_11=2, p_12=8.0, t_12=17, r_c1=0, cw11=[480, 600], cw12=[1200, 1245])
    app.specific_cycle(2, p_21=7350, t_21=1, p_22=8.0, t_22=32, r_c2=0, cw21=[390, 450], cw22=[600, 1020])
    app.specific_cycle(3, p_31=7350, t_31=10, p_32=8.0, t_32=40, r_c3=0, cw31=[450, 480], cw32=[1020, 1200])
