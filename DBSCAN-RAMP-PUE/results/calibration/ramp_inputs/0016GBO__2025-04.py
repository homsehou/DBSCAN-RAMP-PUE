# 0016GBO, 2025-04: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=2, func_time=461, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.577, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[495, 960], window_2=[1035, 1200])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=0.0, t_12=54, r_c1=0, cw11=[495, 765], cw12=[1080, 1200])
    app.specific_cycle(2, p_21=7500, t_21=4, p_22=0.0, t_22=118, r_c2=0, cw21=[825, 960])
    app.specific_cycle(3, p_31=7500, t_31=1, p_32=0.0, t_32=999, r_c3=0, cw31=[765, 825], cw32=[1035, 1080])
