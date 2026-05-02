import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import os
import sys

# ── Chargement ──────────────────────────────────────────────────────────────
CSV_PATH = "./out/ia_log.csv"

if not os.path.isfile(CSV_PATH):
    print(f"Fichier introuvable : {CSV_PATH}")
    sys.exit(1)

df = pd.read_csv(CSV_PATH)
print(f"{len(df)} lignes chargées.")

# Nettoyage basique
df = df.dropna()
df["depth"]       = df["depth"].astype(int)
df["temps_ms"]    = df["temps_ms"].astype(float)
df["total_pieces"]= df["total_pieces"].astype(int)
df["capture"]     = df["capture"].astype(int)

depths = sorted(df["depth"].unique())
cmap   = plt.cm.plasma
colors = {d: cmap(i / max(len(depths) - 1, 1)) for i, d in enumerate(depths)}

# ── Figure principale ────────────────────────────────────────────────────────
fig = plt.figure(figsize=(18, 14), facecolor="#1a1a2e")
fig.suptitle("Analyse des performances du minimax — Jeu de Dames",
             fontsize=17, color="white", fontweight="bold", y=0.98)

gs = gridspec.GridSpec(3, 3, figure=fig, hspace=0.45, wspace=0.35)

LABEL_COLOR = "#cccccc"
GRID_COLOR  = "#333355"

def style_ax(ax, title):
    ax.set_facecolor("#0d0d1a")
    ax.set_title(title, color="white", fontsize=11, pad=8)
    ax.tick_params(colors=LABEL_COLOR, labelsize=8)
    ax.xaxis.label.set_color(LABEL_COLOR)
    ax.yaxis.label.set_color(LABEL_COLOR)
    for spine in ax.spines.values():
        spine.set_edgecolor("#444466")
    ax.grid(color=GRID_COLOR, linestyle="--", linewidth=0.5)

# ── 1. Boxplot temps par depth ───────────────────────────────────────────────
ax1 = fig.add_subplot(gs[0, 0])
style_ax(ax1, "Distribution du temps par depth")
data_box = [df[df["depth"] == d]["temps_ms"].values for d in depths]
bp = ax1.boxplot(data_box, patch_artist=True, medianprops=dict(color="white", linewidth=2))
for patch, d in zip(bp["boxes"], depths):
    patch.set_facecolor(colors[d])
    patch.set_alpha(0.8)
for whisker in bp["whiskers"]:
    whisker.set_color(LABEL_COLOR)
for cap in bp["caps"]:
    cap.set_color(LABEL_COLOR)
for flier in bp["fliers"]:
    flier.set_markerfacecolor(LABEL_COLOR)
    flier.set_markersize(3)
ax1.set_xticks(range(1, len(depths) + 1))
ax1.set_xticklabels(depths)
ax1.set_xlabel("Depth")
ax1.set_ylabel("Temps (ms)")

# ── 2. Moyenne et écart-type par depth ──────────────────────────────────────
ax2 = fig.add_subplot(gs[0, 1])
style_ax(ax2, "Temps moyen ± écart-type")
stats = df.groupby("depth")["temps_ms"].agg(["mean", "std"]).reset_index()
bar_colors = [colors[d] for d in stats["depth"]]
bars = ax2.bar(stats["depth"], stats["mean"], color=bar_colors,
               yerr=stats["std"], capsize=4,
               error_kw=dict(ecolor="white", elinewidth=1.2), alpha=0.85)
ax2.set_xlabel("Depth")
ax2.set_ylabel("Temps moyen (ms)")
for bar, (_, row) in zip(bars, stats.iterrows()):
    ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + row["std"] + 5,
             f"{row['mean']:.0f}", ha="center", va="bottom",
             color="white", fontsize=7)

# ── 3. Temps vs nombre de pièces (scatter) ──────────────────────────────────
ax3 = fig.add_subplot(gs[0, 2])
style_ax(ax3, "Temps vs pièces restantes")
for d in depths:
    sub = df[df["depth"] == d]
    ax3.scatter(sub["total_pieces"], sub["temps_ms"],
                color=colors[d], alpha=0.35, s=12, label=f"d={d}")
ax3.set_xlabel("Pièces totales")
ax3.set_ylabel("Temps (ms)")
legend = ax3.legend(fontsize=7, framealpha=0.3, labelcolor="white")
legend.get_frame().set_facecolor("#1a1a2e")

# ── 4. Temps médian par phase de jeu ────────────────────────────────────────
ax4 = fig.add_subplot(gs[1, 0])
style_ax(ax4, "Temps médian par phase de jeu")

def phase(n):
    if n >= 30: return "Début\n(≥30)"
    elif n >= 15: return "Milieu\n(15-29)"
    else: return "Fin\n(<15)"

df["phase"] = df["total_pieces"].apply(phase)
phase_order = ["Début\n(≥30)", "Milieu\n(15-29)", "Fin\n(<15)"]

for i, d in enumerate(depths):
    sub = df[df["depth"] == d]
    medians = [sub[sub["phase"] == p]["temps_ms"].median() for p in phase_order]
    x = np.arange(len(phase_order)) + i * 0.1 - len(depths) * 0.05
    ax4.plot(x, medians, marker="o", color=colors[d], label=f"d={d}", linewidth=1.5, markersize=4)

ax4.set_xticks(np.arange(len(phase_order)))
ax4.set_xticklabels(phase_order, fontsize=8)
ax4.set_ylabel("Temps médian (ms)")
legend = ax4.legend(fontsize=7, framealpha=0.3, labelcolor="white")
legend.get_frame().set_facecolor("#1a1a2e")

# ── 5. Taux de captures par depth ───────────────────────────────────────────
ax5 = fig.add_subplot(gs[1, 1])
style_ax(ax5, "Taux de captures par depth (%)")
cap_rate = df.groupby("depth")["capture"].mean() * 100
ax5.bar(cap_rate.index, cap_rate.values,
        color=[colors[d] for d in cap_rate.index], alpha=0.85)
ax5.set_xlabel("Depth")
ax5.set_ylabel("% coups avec capture")
for x, y in zip(cap_rate.index, cap_rate.values):
    ax5.text(x, y + 0.5, f"{y:.1f}%", ha="center", color="white", fontsize=8)

# ── 6. Temps capture vs non-capture ─────────────────────────────────────────
ax6 = fig.add_subplot(gs[1, 2])
style_ax(ax6, "Temps : capture vs déplacement")
cap_means  = df.groupby(["depth", "capture"])["temps_ms"].mean().unstack(fill_value=0)
x = np.arange(len(depths))
w = 0.35
if 0 in cap_means.columns:
    ax6.bar(x - w/2, cap_means[0], width=w, label="Déplacement",
            color="#4a9eff", alpha=0.8)
if 1 in cap_means.columns:
    ax6.bar(x + w/2, cap_means[1], width=w, label="Capture",
            color="#ff6b6b", alpha=0.8)
ax6.set_xticks(x)
ax6.set_xticklabels(depths)
ax6.set_xlabel("Depth")
ax6.set_ylabel("Temps moyen (ms)")
legend = ax6.legend(fontsize=8, framealpha=0.3, labelcolor="white")
legend.get_frame().set_facecolor("#1a1a2e")

# ── 7. Évolution du temps au fil des tours (courbe lissée) ──────────────────
ax7 = fig.add_subplot(gs[2, 0:2])
style_ax(ax7, "Évolution du temps au fil des tours (lissage 10 coups)")
for d in depths:
    sub = df[df["depth"] == d].reset_index(drop=True)
    if len(sub) < 10:
        continue
    smooth = sub["temps_ms"].rolling(window=10, min_periods=1).mean()
    ax7.plot(smooth.index, smooth.values, color=colors[d],
             label=f"d={d}", linewidth=1.8, alpha=0.9)
ax7.set_xlabel("Coup n°")
ax7.set_ylabel("Temps lissé (ms)")
legend = ax7.legend(fontsize=8, framealpha=0.3, labelcolor="white", ncol=4)
legend.get_frame().set_facecolor("#1a1a2e")

# ── 8. Tableau récap ─────────────────────────────────────────────────────────
ax8 = fig.add_subplot(gs[2, 2])
ax8.set_facecolor("#0d0d1a")
ax8.axis("off")
ax8.set_title("Récapitulatif par depth", color="white", fontsize=11, pad=8)

recap = df.groupby("depth")["temps_ms"].agg(
    Moyenne="mean", Médiane="median", Max="max", P95=lambda x: x.quantile(0.95)
).reset_index()
recap.columns = ["Depth", "Moy(ms)", "Méd(ms)", "Max(ms)", "P95(ms)"]
for col in ["Moy(ms)", "Méd(ms)", "Max(ms)", "P95(ms)"]:
    recap[col] = recap[col].round(0).astype(int)

table = ax8.table(
    cellText=recap.values,
    colLabels=recap.columns,
    cellLoc="center",
    loc="center"
)
table.auto_set_font_size(False)
table.set_fontsize(8)
table.scale(1, 1.6)
for (row, col), cell in table.get_celld().items():
    cell.set_facecolor("#1a1a2e" if row == 0 else "#0d0d1a")
    cell.set_text_props(color="white")
    cell.set_edgecolor("#444466")
    if row > 0 and col == 0:
        d = int(recap.iloc[row - 1]["Depth"])
        cell.set_facecolor(colors.get(d, "#0d0d1a"))
        cell.get_text().set_color("white")

# ── Sauvegarde ───────────────────────────────────────────────────────────────
out_dir = "./out"
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "benchmark_analyse.png")
plt.savefig(out_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
print(f"Graphique sauvegardé : {out_path}")
plt.show()