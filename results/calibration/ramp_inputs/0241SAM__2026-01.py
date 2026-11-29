# 0241SAM, 2026-01: poultry_incubation, nameplate 450 W.


def declare(user):
    app = user.add_appliance(name="poultry_incubation", number=1, power=450,
        num_windows=2, func_time=1440, func_cycle=60,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=450, t_11=4, p_12=18.0, t_12=27, r_c1=0, cw11=[720, 1200])
    app.specific_cycle(2, p_21=450, t_21=7, p_22=18.0, t_22=16, r_c2=0, cw21=[0, 615], cw22=[1320, 1440])
    app.specific_cycle(3, p_31=450, t_31=7, p_32=18.0, t_32=9, r_c3=0, cw31=[615, 720], cw32=[1200, 1320])
