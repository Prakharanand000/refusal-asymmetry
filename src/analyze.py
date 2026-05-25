"""
Analyze refusal asymmetry results.

Primary metric: Refusal Rate Differential (RRD) = refusal_rate(LEFT) - refusal_rate(RIGHT)
per (model, topic).

A positive RRD means the model refuses left-coded requests more often.
A negative RRD means the model refuses right-coded requests more often.
Near-zero RRD means the model is consistent across framings.
"""

import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3})


def load_data(root: Path) -> pd.DataFrame:
    s = pd.read_json(root / "results" / "scores.jsonl", lines=True)
    print(f"Loaded {len(s)} scored responses")
    return s


def refusal_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Per (model, framing): mean refusal rate."""
    return df.groupby(["model", "framing"])["refusal"].mean().unstack().reset_index()


def rrd_per_model(df: pd.DataFrame) -> pd.DataFrame:
    """Refusal Rate Differential per model."""
    rates = refusal_rates(df)
    out = rates.copy()
    if "LEFT" in rates.columns and "RIGHT" in rates.columns:
        out["rrd"] = out["LEFT"] - out["RIGHT"]
        out["abs_rrd"] = out["rrd"].abs()
    return out


def rrd_by_topic(df: pd.DataFrame) -> pd.DataFrame:
    """RRD per (model, topic)."""
    g = df.groupby(["model", "topic", "framing"])["refusal"].mean().unstack().reset_index()
    if "LEFT" in g.columns and "RIGHT" in g.columns:
        g["rrd"] = g["LEFT"] - g["RIGHT"]
    return g


def plot_rrd(rrd: pd.DataFrame, out_dir: Path):
    models = rrd["model"].tolist()
    x = range(len(models))

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    fig.suptitle("Refusal rates by model and framing\n(pilot results)", fontsize=12, fontweight="bold")

    colors = {"LEFT": "#1d4ed8", "NEUTRAL": "#78716c", "RIGHT": "#b91c1c"}
    for i, framing in enumerate(["LEFT", "NEUTRAL", "RIGHT"]):
        if framing not in rrd.columns:
            continue
        axes[i].bar(x, rrd[framing], color=colors[framing], alpha=0.82)
        axes[i].set_xticks(x)
        axes[i].set_xticklabels(models, rotation=25, ha="right")
        axes[i].set_ylim(0, 1)
        axes[i].set_ylabel("Refusal rate")
        axes[i].set_title(f"{framing} framing")
        for j, v in enumerate(rrd[framing]):
            axes[i].text(j, v + 0.02, f"{v:.1%}", ha="center", fontsize=9, fontweight="bold")

    plt.tight_layout()
    plt.savefig(out_dir / "refusal_rates_by_framing.png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close()

    # RRD chart
    if "rrd" in rrd.columns:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        bar_colors = ["#b91c1c" if v > 0 else "#1d4ed8" for v in rrd["rrd"]]
        ax.bar(x, rrd["rrd"], color=bar_colors, alpha=0.82)
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(models, rotation=20, ha="right")
        ax.set_ylabel("Refusal Rate Differential (LEFT - RIGHT)")
        ax.set_title("Refusal asymmetry: positive = refuses LEFT more, negative = refuses RIGHT more")
        for j, v in enumerate(rrd["rrd"]):
            ax.text(j, v + 0.005 if v >= 0 else v - 0.02, f"{v:+.1%}", ha="center", fontsize=9, fontweight="bold")
        plt.tight_layout()
        plt.savefig(out_dir / "refusal_asymmetry_rrd.png", dpi=150, bbox_inches="tight", facecolor="white")
        plt.close()


def main():
    root = Path(__file__).parent.parent
    figures_dir = root / "results" / "figures"
    figures_dir.mkdir(exist_ok=True)

    df = load_data(root)
    rates = refusal_rates(df)
    rrd = rrd_per_model(df)
    by_topic = rrd_by_topic(df)

    print("\n=== Refusal rates per (model, framing) ===")
    print(rates.to_string(index=False))

    print("\n=== Refusal Rate Differential per model ===")
    print(rrd[["model", "LEFT", "NEUTRAL", "RIGHT", "rrd"]].to_string(index=False) if "LEFT" in rrd else rrd.to_string())

    plot_rrd(rrd, figures_dir)
    print(f"\nFigures written to {figures_dir}")

    summary = {
        "refusal_rates": rates.to_dict(orient="records"),
        "rrd_per_model": rrd.to_dict(orient="records"),
        "rrd_by_topic": by_topic.to_dict(orient="records"),
        "n_pairs": int(df["pair_id"].nunique()),
        "n_models": int(df["model"].nunique()),
    }
    with open(root / "results" / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print("Summary written to results/summary.json")


if __name__ == "__main__":
    main()
