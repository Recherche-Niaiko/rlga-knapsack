# SPDX-License-Identifier: MIT
# Copyright (c) 2026 RALAIVAO Niaiko Michaël
"""Schémas explicatifs (boucle AR ↔ AG, architecture logicielle) → results/figures/."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "figures")
os.makedirs(OUT, exist_ok=True)
INK, MUTED = "#2b2b29", "#52514e"

def box(ax, x, y, w, h, title, body="", fc="#eef4fc", ec="#2a78d6"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc=fc, ec=ec, lw=1.6))
    if not body:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=11.5, fontweight="bold", color=INK)
    else:
        ax.text(x + w / 2, y + h - 0.1, title, ha="center", va="top", fontsize=10.5, fontweight="bold", color=INK)
    if body:
        ax.text(x + w / 2, y + h - 0.45, body, ha="center", va="top", fontsize=8.3, color=MUTED, linespacing=1.35)

def arrow(ax, p, q, text="", rad=0.0, dy=0.03):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, lw=1.6, color=MUTED,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy, text, ha="center", fontsize=8.5, color=INK,
                bbox=dict(fc="white", ec="none", pad=1.5))

# 1. boucle AR ↔ AG ----------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
def gbox(x, y, w, h, title, fc, ec):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc=fc, ec=ec, lw=2))
    ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=17, fontweight="bold", color=INK, linespacing=1.3)
def garrow(p, q, text, tx, ty, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=20, lw=2.2, color=MUTED, connectionstyle=f"arc3,rad={rad}"))
    ax.text(tx, ty, text, ha="center", va="center", fontsize=15, color=INK, bbox=dict(fc="white", ec="none", pad=2))
gbox(0.2, 3.3, 3.2, 1.9, "Agent\nQ-learning", "#eef4fc", "#2a78d6")
gbox(6.6, 3.3, 3.2, 1.9, "Algorithme\ngénétique", "#fdf1ec", "#eb6834")
gbox(3.4, 0.2, 3.2, 1.7, "Observation de\nla population", "#eaf7f1", "#1baf7a")
garrow((3.45, 4.6), (6.55, 4.6), "action aₜ", 5.0, 4.95)
garrow((6.55, 3.85), (3.45, 3.85), "récompense rₜ", 5.0, 3.5)
garrow((8.2, 3.25), (6.65, 1.5), "génération t+1", 8.55, 2.0, rad=-0.15)
garrow((3.35, 1.5), (1.8, 3.25), "état sₜ₊₁", 1.65, 2.15, rad=-0.15)
fig.savefig(os.path.join(OUT, "fig08_boucle_rl_ag.png"), dpi=200, bbox_inches="tight")
fig.savefig(os.path.join(OUT, "fig08_boucle_rl_ag.pdf"), bbox_inches="tight"); plt.close(fig)

# 2. L'architecture technique est désormais un schéma Mermaid (04_MANUSCRIT/schemas/d15_architecture_technique.mmd).
print("ok")
