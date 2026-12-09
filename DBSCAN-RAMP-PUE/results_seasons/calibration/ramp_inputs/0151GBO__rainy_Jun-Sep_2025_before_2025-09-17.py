# 0151GBO, rainy Jun-Sep 2025 | before 2025-09-17: cold_chain, nameplate 220 W.


def declare(user):
    app = user.add_appliance(name="cold_chain", number=1, power=220,
        num_windows=2, func_time=1001, func_cycle=5,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.383, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[0, 975], window_2=[1080, 1440])
    app.specific_cycle(1, p_11=220, t_11=5, p_12=10.0, t_12=25, r_c1=0, cw11=[855, 975], cw12=[1080, 1440])
    app.specific_cycle(2, p_21=220, t_21=9, p_22=10.0, t_22=14, r_c2=0, cw21=[495, 690])
    app.specific_cycle(3, p_31=220, t_31=3, p_32=10.0, t_32=32, r_c3=0, cw31=[0, 495], cw32=[690, 855])
