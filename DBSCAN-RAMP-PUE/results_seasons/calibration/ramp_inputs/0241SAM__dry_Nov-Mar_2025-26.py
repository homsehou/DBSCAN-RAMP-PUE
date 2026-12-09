# 0241SAM, dry Nov-Mar 2025-26: poultry_incubation, nameplate 450 W.


def declare(user):
    app = user.add_appliance(name="poultry_incubation", number=1, power=450,
        num_windows=2, func_time=1440, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=450, t_11=8, p_12=18.0, t_12=24, r_c1=0, cw11=[0, 585], cw12=[1290, 1440])
    app.specific_cycle(2, p_21=450, t_21=3, p_22=18.0, t_22=14, r_c2=0, cw21=[585, 765], cw22=[1065, 1290])
    app.specific_cycle(3, p_31=450, t_31=1, p_32=18.0, t_32=30, r_c3=0, cw31=[765, 1065])
