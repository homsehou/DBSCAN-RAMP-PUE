"""Whole chain of the profitability module: steps 1 to 4 for every productive use of data/equipment.csv.

Tables written in results/tables, figures in results/figures. Run: python3 src/run.py (about 15 seconds).
"""
import pandas as pd

import config
import step1_inputs as inputs
import step2_cash_flows as cash
import step3_uncertainty as unc
import step4_figures as figures


def inputs_row(case):
    """Base values from the complete journal months, with the mean energy and bill over the horizon."""
    b, m = case.base_values(), case.inputs["months"]
    bill = case.known_bill + case.future_energy * case.future_tariff
    return dict(code=case.code, family=case.eq["family"], complete_months=len(m),
                months=f"{m.index.min()} to {m.index.max()}", revenue=b["revenue"],
                revenue_unit="F CFA/kWh" if case.inputs["production"] else "F CFA/month",
                margin_after_purchases=b["margin"], maintenance=b["maintenance"], other=b["other"],
                energy_kWh_month_horizon=case.energy.mean(), bill_F_month_horizon=bill.mean())


def indicators_row(case):
    """Indicators of the base case, with the NPV after payment of the minimum wage (upper bound of labour)."""
    base = case.base_values()
    return dict(code=case.code, family=case.eq["family"], **case.indicators(base),
                npv_with_minimum_wage=case.npv(dict(base, wage=config.MINIMUM_WAGE)))


def chance_curve(case):
    """Share of the draws with a positive NPV for each tested tariff of the future months."""
    return [unc.monte_carlo(unc.with_tariff(case, t), config.DRAWS_PER_TARIFF)["share_positive"]
            for t in config.TARIFFS_TESTED]


def main():
    """Every step for every productive use; tables and figures written, tables returned."""
    cases = [cash.Case(code) for code in inputs.equipment.index]
    example = cash.Case(config.EXAMPLE)
    tables = {
        "inputs": pd.DataFrame([inputs_row(k) for k in cases]),
        "indicators": pd.DataFrame([indicators_row(k) for k in cases]),
        "coverage": pd.concat([k.coverage(k.base_values()) for k in cases], ignore_index=True),
        "sensitivity": pd.concat([unc.sensitivity(k) for k in cases], ignore_index=True),
        "monte_carlo": pd.DataFrame([unc.monte_carlo(k) for k in cases]),
        "thresholds": pd.DataFrame([unc.thresholds(k) for k in cases])}
    chance = pd.DataFrame({k.code: chance_curve(k) for k in cases})
    chance.insert(0, "tariff", config.TARIFFS_TESTED)
    tables["chance_by_tariff"] = chance
    config.TABLES.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(config.TABLES / f"{name}.csv", index=False)
    figures.npv_bars(tables["indicators"])
    figures.chance_by_tariff(chance, {k.code: k.eq["family"] for k in cases})
    figures.tornado(tables["sensitivity"].query("code == @config.EXAMPLE"), config.EXAMPLE,
                    example.npv(example.base_values()), example.inputs["share_purchases"] == 0)
    return tables


if __name__ == "__main__":
    main()
    print("Tables in", config.TABLES, "and figures in", config.FIGURES)
