# 0016GBO, 2025-03: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=3, func_time=360, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=0.895, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[645, 780], window_2=[810, 975], window_3=[1035, 1200])
    app.specific_cycle(1, p_11=7500, t_11=1, p_12=10.0, t_12=350, r_c1=0, cw11=[900, 975], cw12=[1065, 1095])
    app.specific_cycle(2, p_21=7500, t_21=1, p_22=10.0, t_22=57, r_c2=0, cw21=[645, 780], cw22=[1095, 1200])
    app.specific_cycle(3, p_31=7500, t_31=3, p_32=10.0, t_32=105, r_c3=0, cw31=[810, 900], cw32=[1035, 1065])
