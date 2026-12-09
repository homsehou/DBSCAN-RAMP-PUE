"""Step 4: figures of the module (NPV of the base case, chance of a positive NPV by tariff, sensitivity)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

import config

FAMILY_COLOURS = {"mill": "#8c6d31", "tailoring": "#7b4173", "cold": "#3182bd", "incubator": "#e6550d"}
CODE_COLOURS = {"0097SAM": "#8c510a", "0043SAM": "#d8b365", "0154GBO": "#5a3a0a", "0243SAM": "#7b4173",
                "0242SAM": "#08519c", "0157GBO": "#6baed6", "0245SAM": "#31a354", "0241SAM": "#e6550d"}
LO, HI = config.SENSITIVITY_FACTORS
FACTORS = f"(x{LO:g} / x{HI:g})"
LABELS = {"revenue": f"Revenue {FACTORS}", "wage": "Minimum wage paid", "energy": f"Energy {FACTORS}",
          "rate": f"Discount rate ({100 * config.RATE_RANGE[0]:g} / {100 * config.RATE_RANGE[1]:g} %)",
          "maintenance": f"Maintenance {FACTORS}", "price": f"Equipment price (x{config.PRICE_FACTOR:g})",
          "growth": f"Growth (+{100 * config.GROWTH_HIGH:g} %/year)", "margin": f"Margin {FACTORS}",
          "other": f"Other costs {FACTORS}"}


def save(fig, name):
    """Figure written in results/figures."""
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES / name, dpi=150)
    plt.close(fig)


def npv_bars(table):
    """NPV of the base case, one bar per productive use, coloured by family."""
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.bar(table["code"], table["npv"] / 1e6, color=[FAMILY_COLOURS[f] for f in table["family"]])
    ax.axhline(0, color="black", lw=0.8)
    for x, y in zip(table["code"], table["npv"] / 1e6):
        ax.text(x, y, f"{y:+.2f}", ha="center", va="bottom" if y >= 0 else "top", fontsize=8)
    ax.set_ylabel("NPV over 10 years (million F CFA)")
    ax.set_title(f"Base case: tariff {config.FUTURE_TARIFF:.0f} F CFA/kWh, "
                 f"discount rate {100 * config.DISCOUNT:.0f} %/year", pad=28)
    ax.legend(handles=[Patch(color=c, label=f) for f, c in FAMILY_COLOURS.items()], fontsize=8, ncol=4,
              loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.tight_layout()
    save(fig, "f1_npv_base_case.png")


def chance_by_tariff(chance, families):
    """Share of the draws with a positive NPV for each tariff of the future months (one column per code)."""
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for code, family in families.items():
        ax.plot(chance["tariff"], 100 * chance[code], marker="o", label=code, color=CODE_COLOURS[code],
                ls="-" if family in config.PRODUCTION else "--")
    ax.set_xlabel("Tariff of the future months (F CFA/kWh)")
    ax.set_ylabel("Draws with a positive NPV (%)")
    ax.set_title("Solid lines: revenue per kWh (mills, tailoring); dashed lines: mean monthly sales (cold, "
                 "incubator)", fontsize=9)
    ax.set_ylim(-3, 103)
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, "f2_chance_positive_npv.png")


def tornado(table, code, base_npv, no_purchases):
    """NPV with one value at a time at its low and at its high value; bars starting at the base case.

    Values without effect on the NPV left out, and the margin too for an activity without purchases."""
    rows = table[table["value"].isin(LABELS) & ~((table["value"] == "margin") & no_purchases)]
    rows = rows[(rows[["npv_low", "npv_high"]] - base_npv).abs().max(axis=1) > 0.5]
    rows = rows.assign(width=(rows["npv_high"] - rows["npv_low"]).abs()).sort_values("width")
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    y, base = np.arange(len(rows)), base_npv / 1e6
    ax.barh(y, rows["npv_low"] / 1e6 - base, left=base, color="#455B69", label="low value")
    ax.barh(y, rows["npv_high"] / 1e6 - base, left=base, color="#F59E00", label="high value")
    ax.set_yticks(y, [LABELS[v] for v in rows["value"]])
    ax.axvline(base, color="black", lw=1)
    ax.axvline(0, color="grey", lw=0.8, ls=":")
    ax.set_xlabel("NPV over 10 years (million F CFA)")
    ax.set_title(f"{code}: NPV when one value changes, the others at the base case", fontsize=11)
    ax.legend(fontsize=9, loc="lower right", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save(fig, f"f3_sensitivity_{code}.png")
