# 0017SAM, rainy Apr-mid Jul 2024 | before 2025-09-25: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1260, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.366, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 540], window_2=[705, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=8.0, t_12=33, r_c1=0, cw11=[465, 540], cw12=[705, 900])
    app.specific_cycle(2, p_21=276, t_21=2, p_22=8.0, t_22=13, r_c2=0, cw21=[0, 465], cw22=[1020, 1230])
    app.specific_cycle(3, p_31=276, t_31=8, p_32=8.0, t_32=46, r_c3=0, cw31=[900, 1020], cw32=[1230, 1440])
