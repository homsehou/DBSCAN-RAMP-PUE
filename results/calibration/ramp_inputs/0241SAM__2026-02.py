# 0241SAM, 2026-02: poultry_incubation, nameplate 450 W.


def declare(user):
    app = user.add_appliance(name="poultry_incubation", number=1, power=450,
        num_windows=2, func_time=1024, func_cycle=15,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 870], window_2=[915, 1440])
    app.specific_cycle(1, p_11=450, t_11=4, p_12=18.0, t_12=28, r_c1=0, cw11=[675, 870], cw12=[915, 1155])
    app.specific_cycle(2, p_21=450, t_21=4, p_22=18.0, t_22=24, r_c2=0, cw21=[0, 345], cw22=[1155, 1410])
    app.specific_cycle(3, p_31=450, t_31=8, p_32=18.0, t_32=7, r_c3=0, cw31=[345, 675], cw32=[1410, 1440])
