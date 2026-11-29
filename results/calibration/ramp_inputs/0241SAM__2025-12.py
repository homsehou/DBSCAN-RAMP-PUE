# 0241SAM, 2025-12: poultry_incubation, nameplate 450 W.


def declare(user):
    app = user.add_appliance(name="poultry_incubation", number=1, power=450,
        num_windows=2, func_time=1440, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=450, t_11=1, p_12=18.0, t_12=10, r_c1=0, cw11=[780, 1035], cw12=[1095, 1125])
    app.specific_cycle(2, p_21=450, t_21=3, p_22=18.0, t_22=14, r_c2=0, cw21=[645, 780], cw22=[1035, 1095])
    app.specific_cycle(3, p_31=450, t_31=8, p_32=18.0, t_32=26, r_c3=0, cw31=[0, 645], cw32=[1125, 1440])
