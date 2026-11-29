# 0242SAM, rainy Apr-mid Jul 2026: cold_chain, nameplate 276 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=276,
        num_windows=2, func_time=1215, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.0, window_1=[0, 765], window_2=[945, 1440])
    app.specific_cycle(1, p_11=276, t_11=1, p_12=0.0, t_12=13, r_c1=0, cw11=[0, 450], cw12=[945, 1065])
    app.specific_cycle(2, p_21=276, t_21=11, p_22=0.0, t_22=12, r_c2=0, cw21=[450, 600], cw22=[1065, 1275])
    app.specific_cycle(3, p_31=276, t_31=1, p_32=0.0, t_32=999, r_c3=0, cw31=[600, 765], cw32=[1275, 1440])
