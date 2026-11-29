# 0245SAM, rainy mid Sep-Oct 2025: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=3, func_time=855, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.773, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 375], window_2=[420, 1155], window_3=[1380, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=6.0, t_12=9, r_c1=0, cw11=[60, 375], cw12=[1380, 1440])
    app.specific_cycle(2, p_21=276, t_21=1, p_22=6.0, t_22=11, r_c2=0, cw21=[420, 450], cw22=[600, 1155])
    app.specific_cycle(3, p_31=276, t_31=19, p_32=6.0, t_32=1, r_c3=0, cw31=[0, 60], cw32=[450, 600])
