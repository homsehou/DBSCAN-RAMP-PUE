# 0097SAM, 2025-05: grain_milling, nameplate 7350 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7350,
        num_windows=2, func_time=562, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=0,
        occasional_use=1.000, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[390, 615], window_2=[735, 1275])
    app.specific_cycle(1, p_11=7350, t_11=4, p_12=8.0, t_12=12, r_c1=0, cw11=[1095, 1125], cw12=[1215, 1275])
    app.specific_cycle(2, p_21=7350, t_21=2, p_22=8.0, t_22=10, r_c2=0, cw21=[390, 615], cw22=[735, 1035])
    app.specific_cycle(3, p_31=7350, t_31=12, p_32=8.0, t_32=16, r_c3=0, cw31=[1035, 1095], cw32=[1125, 1215])
