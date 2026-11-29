# 0017SAM, dry mid Jul-mid Sep 2024 | before 2025-09-25: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1155, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 480], window_2=[735, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=0.7, t_12=33, r_c1=0, cw11=[0, 255], cw12=[735, 975])
    app.specific_cycle(2, p_21=276, t_21=8, p_22=0.7, t_22=111, r_c2=0, cw21=[1200, 1440])
    app.specific_cycle(3, p_31=276, t_31=1, p_32=0.7, t_32=999, r_c3=0, cw31=[255, 480], cw32=[975, 1200])
