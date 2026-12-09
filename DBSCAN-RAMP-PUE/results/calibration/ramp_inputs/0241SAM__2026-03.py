# 0241SAM, 2026-03: poultry_incubation, nameplate 450 W.


def declare(user):
    app = user.add_appliance(name="poultry_incubation", number=1, power=450,
        num_windows=2, func_time=1069, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 810], window_2=[825, 1440])
    app.specific_cycle(1, p_11=450, t_11=1, p_12=18.0, t_12=9, r_c1=0, cw11=[615, 810], cw12=[825, 1125])
    app.specific_cycle(2, p_21=450, t_21=3, p_22=18.0, t_22=14, r_c2=0, cw21=[0, 285], cw22=[1125, 1395])
    app.specific_cycle(3, p_31=450, t_31=8, p_32=18.0, t_32=5, r_c3=0, cw31=[285, 615], cw32=[1395, 1440])
