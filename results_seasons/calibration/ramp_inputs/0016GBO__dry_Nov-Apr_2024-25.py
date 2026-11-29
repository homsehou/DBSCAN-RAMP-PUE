# 0016GBO, dry Nov-Apr 2024-25: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=1, func_time=529, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.850, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[465, 1215])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=10.0, t_12=77, r_c1=0, cw11=[555, 810])
    app.specific_cycle(2, p_21=7500, t_21=4, p_22=10.0, t_22=119, r_c2=0, cw21=[810, 1080])
    app.specific_cycle(3, p_31=7500, t_31=1, p_32=10.0, t_32=999, r_c3=0, cw31=[465, 555], cw32=[1080, 1215])
