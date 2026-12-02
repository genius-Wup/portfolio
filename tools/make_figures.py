"""Generate the two figures used on the portfolio site.

All numbers are either recomputed here from jade/Datasets or taken from the
project's own evidence memo (reported_* fields). Nothing is invented.

Run:  python portfolio/tools/make_figures.py
Out:  portfolio/site/assets/img/fig-*.png  +  portfolio/tools/stats.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
IMG = SITE / "assets" / "img"


def find_data() -> Path:
    """Locate the Project 02 CSVs without hard-coding one machine layout."""
    candidates = [
        SITE.parent.parent / "jade" / "Datasets",   # kit layout: <workspace>/portfolio/site
        SITE.parent / "jade" / "Datasets",
        SITE / "data" / "Datasets",
        Path.cwd() / "jade" / "Datasets",
        Path.cwd() / "data" / "Datasets",
    ]
    for candidate in candidates:
        if (candidate / "labels.csv").exists():
            return candidate
    raise SystemExit(
        "Could not find the Project 02 CSVs. Place Datasets/ next to this folder "
        "or run from the folder that contains jade/Datasets."
    )


DATA = find_data()

THEMES = {
    "light": dict(bg="#FAF8F3", ink="#15181D", muted="#6F6A62", rule="#E3DED3", ref="#A39B8B",
                  grid="#EDE8DE", bar="#8E97A3", accent="#B45309", track="#F1ECE2"),
    "dark": dict(bg="#12151A", ink="#F2EEE6", muted="#9A958B", rule="#2A2F37", ref="#6B7280",
                 grid="#21262D", bar="#78828F", accent="#F59E0B", track="#1A1F26"),
}

SS = 4  # supersample factor

# ---------------------------------------------------------------- data


def player_table() -> tuple[pd.DataFrame, dict]:
    labels = pd.read_csv(DATA / "labels.csv")
    stats = pd.concat(
        [
            pd.read_csv(DATA / "match_stats_part1.csv"),
            pd.read_csv(DATA / "match_stats_part2.csv"),
        ]
    )
    stats["match_acc"] = stats.hits / stats.shots_fired
    agg = stats.groupby("player_id").agg(
        acc=("match_acc", "mean"),
        acc_sd=("match_acc", "std"),
        rt=("avg_reaction_ms", "median"),
        rt_sd=("avg_reaction_ms", "std"),
        pre=("prefire_rate", "mean"),
        pre_sd=("prefire_rate", "std"),
        spd=("max_speed_mps", "mean"),
    )
    df = labels.merge(agg, left_on="player_id", right_index=True)
    meta = dict(
        players=int(len(df)),
        positives=int(df.label.sum()),
        prevalence=round(float(df.label.mean()), 4),
        matches=int(pd.read_csv(DATA / "matches.csv").shape[0]),
        match_rows=int(stats.shape[0]),
        logins=int(pd.read_csv(DATA / "logins.csv").shape[0]),
        reports=int(pd.read_csv(DATA / "reports.csv").shape[0]),
    )
    return df, meta


def auc(score, target) -> float:
    score = np.asarray(score, float)
    target = np.asarray(target)
    order = np.argsort(score)
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    n1 = int(target.sum())
    n0 = len(target) - n1
    return float((ranks[target == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


# ---------------------------------------------------------------- drawing


def font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    names = {
        "regular": ["segoeui.ttf", "arial.ttf"],
        "semibold": ["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"],
        "bold": ["segoeuib.ttf", "arialbd.ttf"],
    }[weight]
    for name in names:
        path = Path("C:/Windows/Fonts") / name
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def dot_chart(path: Path, rows, xlim, theme_name, title, subtitle,
              tick_step, note=None, ref_line=None, size=(1200, 430)):
    t = THEMES[theme_name]
    w, h = size
    img = Image.new("RGB", (w * SS, h * SS), t["bg"])
    d = ImageDraw.Draw(img)

    def S(v):
        return int(round(v * SS))

    f_title = font(S(25), "semibold")
    f_sub = font(S(14), "regular")
    f_lab = font(S(14), "regular")
    f_val = font(S(14), "semibold")
    f_tick = font(S(12), "regular")

    pad_l = 300
    pad_r = 150
    pad_t = 118
    pad_b = 74
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    d.text((S(40), S(34)), title, font=f_title, fill=t["ink"])
    d.text((S(40), S(72)), subtitle, font=f_sub, fill=t["muted"])

    x0, x1 = xlim
    def X(v):
        return pad_l + (v - x0) / (x1 - x0) * plot_w

    # ticks + grid
    tick = x0
    while tick <= x1 + 1e-9:
        gx = X(tick)
        d.line([(S(gx), S(pad_t - 8)), (S(gx), S(pad_t + plot_h))], fill=t["grid"], width=S(1))
        label = f"{tick:.2f}" if x1 - x0 <= 0.35 else f"{tick:.1f}"
        d.text((S(gx), S(pad_t + plot_h + 16)), label, font=f_tick, fill=t["muted"], anchor="ma")
        tick = round(tick + tick_step, 6)

    n = len(rows)
    slot = plot_h / n

    for i, (label, value, kind) in enumerate(rows):
        cy = pad_t + slot * (i + 0.5)
        d.text((S(pad_l - 26), S(cy)), label, font=f_lab, fill=t["ink"], anchor="rm")
        d.line([(S(X(x0) + 2), S(cy)), (S(X(value)), S(cy))], fill=t["grid"], width=S(2))
        dot = S(X(value))
        r = S(8)
        colour = t["accent"] if kind == "accent" else t["bar"]
        d.ellipse([dot - r - S(3), S(cy) - r - S(3), dot + r + S(3), S(cy) + r + S(3)], fill=t["bg"])
        d.ellipse([dot - r, S(cy) - r, dot + r, S(cy) + r], fill=colour)
        fg = t["ink"] if kind == "accent" else t["muted"]
        d.text((S(X(value) + 22), S(cy)), f"{value:.3f}", font=f_val, fill=fg, anchor="lm")

    if ref_line is not None:
        gx = X(ref_line)
        y = pad_t - 10
        while y < pad_t + plot_h + 6:
            d.line([(S(gx), S(y)), (S(gx), S(y + 7))], fill=t["ref"], width=S(2))
            y += 15
        d.text((S(gx), S(pad_t + plot_h + 40)), note or "", font=f_tick,
               fill=t["ref"], anchor="ma")

    img = img.resize((w, h), Image.LANCZOS)
    img.save(path, optimize=True)


# ---------------------------------------------------------------- main


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    df, meta = player_table()

    features = {
        "Season accuracy std": auc(df.acc_sd, df.label),
        "Prefire-rate std": auc(df.pre_sd, df.label),
        "Prefire rate (mean)": auc(df.pre, df.label),
        "Season accuracy": auc(df.acc, df.label),
        "Reaction time (median)": auc(df.rt, df.label),
        "Reaction time std": auc(df.rt_sd, df.label),
        "Max speed (mean)": auc(df.spd, df.label),
    }
    ranked = sorted(features.items(), key=lambda kv: kv[1], reverse=True)
    reported = {
        "logreg_auc": 0.766,
        "rf_auc": 0.878,
        "final_auc": 0.9775,
        "final_f1_val": 68.22,
        "precision_test": 91.3,
        "recall_test": 45.8,
        "f1_test": 61.04,
    }

    for theme in ("light", "dark"):
        dot_chart(
            IMG / f"fig-signal-{theme}.png",
            [(k, v, "accent" if v == ranked[0][1] else "muted") for k, v in ranked],
            xlim=(0.44, 0.64),
            theme_name=theme,
            title="Hand-built aggregates barely beat chance",
            subtitle="Single-feature ROC AUC on 4,160 players (labels: 360 positive, 8.65%)",
            tick_step=0.05,
            ref_line=0.5,
            note="0.50 = chance",
        )
        dot_chart(
            IMG / f"fig-model-{theme}.png",
            [
                ("Logistic regression - 30 aggregates", reported["logreg_auc"], "muted"),
                ("Random forest - 30 aggregates", reported["rf_auc"], "muted"),
                ("HGB + RF blend - 736 features", reported["final_auc"], "accent"),
            ],
            xlim=(0.70, 1.02),
            theme_name=theme,
            title="Relational and temporal features do the work",
            subtitle="Validation ROC AUC, same split and same 4% positive rate",
            tick_step=0.05,
        )

    stats = {
        "dataset": meta,
        "feature_auc": {k: round(v, 4) for k, v in ranked},
        "reported": reported,
        "within_player_accuracy_sd": {
            "median": round(float(df.acc_sd.median()), 4),
            "p90": round(float(df.acc_sd.quantile(0.90)), 4),
        },
    }
    (HERE / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()



