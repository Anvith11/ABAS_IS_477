"""Create figures from the integrated 500 m grid-month data and analysis tables.

Inputs : data/integrated_grid-month.csv, results/tables/*.csv (from analysis.py
         and resolution_comparison.py)
Outputs: results/figures/*.png

Maps draw each 500 m cell as an exact square (grid cells are equal-area in
meters). Light gray = cell has other activity but the mapped source was not
observed there; it is never drawn as zero.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, LinearSegmentedColormap
import numpy as np
import pandas as pd

from analysis import ROOT, load, cell_table

TEXT, TEXT2, GRID, MISSING = "#191919", "#666666", "#e6e6e6", "#dcdcdc"
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])
SEQ_OR = LinearSegmentedColormap.from_list("seq_orange", ["#fde3d3", "#f9b58f", "#f47230", "#c4511b", "#8a3610"])
plt.rcParams.update({"font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
                     "ytick.color": TEXT2, "axes.edgecolor": GRID, "axes.titleweight": "bold",
                     "axes.titlesize": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 150, "savefig.bbox": "tight"})


def grid_image(c, col, x0, y0, nx, ny):
    img = np.full((ny, nx), np.nan)
    present = np.zeros((ny, nx), bool)
    for x, y, v in zip(c.grid_x, c.grid_y, c[col]):
        present[y - y0, x - x0] = True
        img[y - y0, x - x0] = v
    return img, present


def draw_map(ax, c, col, title, cmap=SEQ, norm=None, label=None, outline=None, extent_info=None):
    x0, y0, nx, ny = extent_info
    img, present = grid_image(c, col, x0, y0, nx, ny)
    bg = np.where(present & np.isnan(img), 1.0, np.nan)
    ax.imshow(bg, origin="lower", cmap=LinearSegmentedColormap.from_list("m", [MISSING, MISSING]), interpolation="nearest")
    im = ax.imshow(img, origin="lower", cmap=cmap, norm=norm, interpolation="nearest")
    if outline is not None:
        ax.scatter(outline.grid_x - x0, outline.grid_y - y0, s=22, marker="s", facecolors="none",
                   edgecolors=TEXT, linewidths=0.9)
    ax.set_title(title, loc="left")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    cb = plt.colorbar(im, ax=ax, fraction=0.035, pad=0.01)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=8)
    if label:
        cb.set_label(label, fontsize=9, color=TEXT2)
    return im


def main():
    tables, figs = ROOT / "results/tables", ROOT / "results/figures"
    figs.mkdir(parents=True, exist_ok=True)
    d = load(ROOT / "data/integrated_grid-month.csv")
    cells = cell_table(d, 500)
    pr = pd.read_csv(tables / "priority_cells_all.csv")
    x0, y0 = cells.grid_x.min(), cells.grid_y.min()
    ext = (x0, y0, cells.grid_x.max() - x0 + 1, cells.grid_y.max() - y0 + 1)

    # Figure 1: where to prioritize - volume-driven priority vs. severity hotspots.
    sev = pr[pr.known_injury_status >= 100].copy()
    p0 = d.injury_crashes.sum() / d.known_injury_status.sum()
    sev["shrunk"] = (sev.injury_crashes + 100 * p0) / (sev.known_injury_status + 100)
    sevtop = pd.read_csv(tables / "severity_hotspots_top25.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 6.6))
    draw_map(axes[0], pr, "priority_score", "A. Priority score (crash harm + 311 demand)",
             label="weighted percentile score", outline=pr.head(25), extent_info=ext)
    draw_map(axes[1], sev, "shrunk_injury_share" if "shrunk_injury_share" in sev else "shrunk",
             "B. Injury share of crashes (cells with 100+ crashes)", cmap=SEQ_OR,
             label="share of crashes with injuries (shrunk)", outline=sevtop, extent_info=ext)
    fig.suptitle("Chicago traffic-safety priorities, 500 m grid, 2019–2023", x=0.02, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.02, 0.02, "Outlined: top 25 cells in each ranking. Gray: no observation for that measure. "
             "Counts are not adjusted for traffic volume.", color=TEXT2, fontsize=8.5)
    fig.savefig(figs / "fig1_priority_and_severity_maps.png")
    plt.close(fig)

    # Figure 2: the three sources side by side.
    fig, axes = plt.subplots(1, 3, figsize=(14, 5.4))
    def qnorm(col):  # log scale clipped to the 5th-99th percentile so contrast is visible
        v = cells[col].dropna()
        return LogNorm(max(1, v.quantile(0.05)), v.quantile(0.99), clip=True)
    draw_map(axes[0], cells, "crashes", "Crashes (total)", norm=qnorm("crashes"), extent_info=ext)
    draw_map(axes[1], cells, "road_requests", "311 road-infrastructure requests (total)",
             norm=qnorm("road_requests"), extent_info=ext)
    draw_map(axes[2], cells, "violations_per_camera_month", "Speed-camera violations per observed month",
             norm=qnorm("violations_per_camera_month"), extent_info=ext)
    fig.suptitle("Integrated sources by 500 m cell, 2019–2023 (log color scale)", x=0.02, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.02, 0.03, f"Cameras observed in {int(cells.has_camera.sum())} of {len(cells)} cells; "
             "gray cells have no camera, which is unknown speeding, not zero.", color=TEXT2, fontsize=8.5)
    fig.savefig(figs / "fig2_source_maps.png")
    plt.close(fig)

    # Figure 3: monthly trends as small multiples (one y-axis each).
    m = pd.read_csv(tables / "monthly_trends.csv")
    m["date"] = pd.to_datetime(m["month"])
    panels = [("crashes", "Crashes per month", BLUE), ("injury_share", "Share of crashes with injuries", ORANGE),
              ("road_requests", "311 road requests per month", AQUA),
              ("violations_per_camera_record", "Violations per camera-day record", YELLOW)]
    fig, axes = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
    for ax, (col, title, color) in zip(axes, panels):
        ax.plot(m.date, m[col], color=color, lw=2)
        ax.set_title(title, loc="left")
        ax.grid(axis="y", color=GRID, lw=0.8)
        if col == "injury_share":
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    for ax in axes:
        ax.axvline(pd.Timestamp("2020-03-15"), color=TEXT2, lw=0.8, ls=":")
    axes[0].annotate("Mar 2020: COVID-19 stay-at-home", xy=(pd.Timestamp("2020-04-01"), m.crashes.min()),
                     xytext=(pd.Timestamp("2020-09-01"), m.crashes.min()), va="center", color=TEXT2, fontsize=8,
                     arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
    axes[3].axvline(pd.Timestamp("2021-03-01"), color=TEXT2, lw=0.8, ls="--")
    axes[3].text(pd.Timestamp("2021-01-20"), 70, "Mar 2021: tickets start\nat 6 mph over the limit", color=TEXT2, fontsize=8, ha="right")
    fig.suptitle("Citywide monthly trends, 2019–2023", x=0.02, ha="left", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(figs / "fig3_monthly_trends.png")
    plt.close(fig)

    # Figure 4: relationships at the cell level.
    corr = pd.read_csv(tables / "correlations.csv")
    def rho(lbl, x, y):
        r = corr[(corr.analysis == lbl) & (corr.x == x) & (corr.y == y)].iloc[0]
        return f"Spearman ρ = {r.spearman_rho:.2f}, n = {int(r.n)}"
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    s = cells.dropna(subset=["road_requests", "crashes"])
    axes[0].scatter(s.road_requests, s.crashes, s=9, color=BLUE, alpha=0.35, edgecolors="none")
    axes[0].set(xscale="log", yscale="log", xlabel="311 road requests, 2019–2023", ylabel="Crashes, 2019–2023")
    axes[0].set_title("A. All cells: crashes vs. 311 requests", loc="left")
    axes[0].text(0.03, 0.95, rho("cell 2019-2023 totals", "road_requests", "crashes"), transform=axes[0].transAxes, va="top", color=TEXT2, fontsize=9)
    cc = cells[cells.has_camera]
    axes[1].scatter(cc.violations_per_camera_month, cc.crashes, s=26, color=ORANGE, alpha=0.8, edgecolors="white", linewidths=0.8)
    axes[1].set(xscale="log", yscale="log", xlabel="Violations per observed camera month", ylabel="Crashes, 2019–2023")
    axes[1].set_title("B. Camera cells: crashes vs. recorded speeding", loc="left")
    axes[1].text(0.03, 0.95, rho("camera cells 2019-2023", "violations_per_camera_month", "crashes"), transform=axes[1].transAxes, va="top", color=TEXT2, fontsize=9)
    for ax in axes:
        ax.grid(color=GRID, lw=0.6)
    fig.tight_layout()
    fig.savefig(figs / "fig4_relationships.png")
    plt.close(fig)

    # Figure 5: robustness across spatial resolutions.
    rc = tables / "resolution_comparison.csv"
    if rc.exists():
        r = pd.read_csv(rc).set_index("resolution")
        metrics = [("rho_requests_crashes_celltotal", "311 requests ~ crashes (cell totals)"),
                   ("rho_requests_crashes_cellmonth", "311 requests ~ crashes (cell-month)"),
                   ("rho_requests_crashes_withincell", "311 requests ~ crashes (within cell over time)"),
                   ("rho_requests_injury_share_celltotal", "311 requests ~ injury share (cell totals)"),
                   ("rho_violations_crashes_cameracells", "Violations ~ crashes (camera cells)"),
                   ("rho_violations_injury_share_cellmonth", "Violations ~ injury share (cell-month)")]
        colors = [BLUE, ORANGE, AQUA, YELLOW]
        markers = ["o", "s", "D", "^"]
        fig, ax = plt.subplots(figsize=(9, 4.8))
        ypos = np.arange(len(metrics))[::-1]
        for i, (res, color) in enumerate(zip(r.index, colors)):
            ax.scatter(r.loc[res, [k for k, _ in metrics]], ypos + (1.5 - i) * 0.12, s=55, color=color,
                       marker=markers[i], edgecolors="white", linewidths=1, label=res, zorder=3)
        ax.axvline(0, color=TEXT2, lw=0.8)
        ax.set_yticks(ypos, [lbl for _, lbl in metrics])
        ax.set_xlabel("Spearman rank correlation")
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.legend(frameon=False, loc="lower right", fontsize=9)
        ax.set_title("Associations by spatial resolution", loc="left", fontsize=13)
        fig.tight_layout()
        fig.savefig(figs / "fig5_resolution_comparison.png")
        plt.close(fig)
    print(f"figures written to {figs.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
