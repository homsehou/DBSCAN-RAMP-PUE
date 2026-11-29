# 0152GBO, dry Nov-Apr 2024-25: poultry_incubation, nameplate 200 W.


def declare(user):
    app = user.add_appliance(name="poultry_incubation", number=1, power=200,
        num_windows=2, func_time=1440, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 720], window_2=[720, 1440])
    app.specific_cycle(1, p_11=200, t_11=5, p_12=24.0, t_12=28, r_c1=0, cw11=[435, 735], cw12=[1095, 1185])
    app.specific_cycle(2, p_21=200, t_21=13, p_22=24.0, t_22=18, r_c2=0, cw21=[270, 435], cw22=[735, 1095])
    app.specific_cycle(3, p_31=200, t_31=13, p_32=24.0, t_32=7, r_c3=0, cw31=[0, 270], cw32=[1185, 1440])
