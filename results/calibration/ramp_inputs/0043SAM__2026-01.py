# 0043SAM, 2026-01: grain_milling, nameplate 7500 W.


def declare(user):
    app = user.add_appliance(name="grain_milling", number=1, power=7500,
        num_windows=2, func_time=720, func_cycle=10,
        fixed="yes", fixed_cycle=3, continuous_duty_cycle=1,
        occasional_use=0.419, flat="no", thermal_p_var=0,
        time_fraction_random_variability=0, pref_index=0, wd_we_type=2)
    app.windows(random_var_w=0.1, window_1=[465, 660], window_2=[750, 1275])
    app.specific_cycle(1, p_11=7500, t_11=3, p_12=32.0, t_12=32, r_c1=0, cw11=[750, 915], cw12=[1080, 1215])
    app.specific_cycle(2, p_21=7500, t_21=10, p_22=32.0, t_22=16, r_c2=0, cw21=[1035, 1080], cw22=[1215, 1275])
    app.specific_cycle(3, p_31=7500, t_31=6, p_32=32.0, t_32=26, r_c3=0, cw31=[465, 660], cw32=[915, 1035])
