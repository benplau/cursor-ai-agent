#!/usr/bin/env python3
"""Generate a one-page PDF presenting the neutron star fun fact."""

import io
import math
import os

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib import patheffects as pe
import numpy as np
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


OUTPUT_PATH = "/workspace/neutron_star_fun_fact.pdf"
PAGE_W, PAGE_H = letter


def draw_starfield(ax, n_stars=180):
    rng = np.random.default_rng(42)
    x = rng.uniform(0, 1, n_stars)
    y = rng.uniform(0, 1, n_stars)
    sizes = rng.uniform(0.5, 3.5, n_stars)
    brightness = rng.uniform(0.4, 1.0, n_stars)
    ax.scatter(x, y, s=sizes, c=brightness, cmap="Blues_r", alpha=0.85, zorder=1)
    for _ in range(12):
        sx, sy = rng.uniform(0.05, 0.95), rng.uniform(0.05, 0.95)
        ax.scatter([sx], [sy], s=rng.uniform(8, 18), c="#fff8e7", alpha=0.9, zorder=2)


def make_size_comparison_image():
    fig, ax = plt.subplots(figsize=(6.2, 2.4), facecolor="#0a0e1a")
    ax.set_facecolor("#0a0e1a")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")

    # Earth
    earth = plt.Circle((1.8, 2), 0.55, color="#4a9eff", ec="#7ec8ff", lw=2, zorder=3)
    ax.add_patch(earth)
    ax.text(1.8, 0.7, "Earth\n~8,000 mi wide", ha="center", va="top",
            color="#b8d4f0", fontsize=11, fontweight="bold")

    # Neutron star (tiny but massive)
    ns = plt.Circle((5.5, 2), 0.12, color="#ff6b9d", ec="#ffb3cc", lw=2, zorder=4)
    ax.add_patch(ns)
    glow = plt.Circle((5.5, 2), 0.35, color="#ff6b9d", alpha=0.15, zorder=2)
    ax.add_patch(glow)
    ax.annotate("", xy=(5.35, 2), xytext=(2.4, 2),
                arrowprops=dict(arrowstyle="<->", color="#ffd166", lw=2))
    ax.text(3.9, 2.35, "fits inside a city!", ha="center", color="#ffd166", fontsize=10)

    ax.text(5.5, 0.7, "Neutron Star\n~12 mi across", ha="center", va="top",
            color="#ffb3cc", fontsize=11, fontweight="bold")

    # Sun for scale reference
    sun = plt.Circle((8.5, 2), 0.75, color="#ffd166", ec="#ffe08a", lw=2, zorder=3)
    ax.add_patch(sun)
    ax.text(8.5, 0.7, "Sun\n(for mass context)", ha="center", va="top",
            color="#ffe08a", fontsize=10, fontweight="bold")

    ax.text(5, 3.55, "Size Comparison", ha="center", color="white",
            fontsize=14, fontweight="bold")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf


def make_mass_comparison_image():
    fig, ax = plt.subplots(figsize=(6.2, 2.6), facecolor="#0a0e1a")
    ax.set_facecolor("#0a0e1a")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(5, 4.55, "Mass Comparison", ha="center", color="white",
            fontsize=14, fontweight="bold")

    # Teaspoon
    spoon_x, spoon_y = 2.2, 2.3
    spoon_body = mpatches.FancyBboxPatch(
        (spoon_x - 0.35, spoon_y - 0.15), 0.7, 0.3,
        boxstyle="round,pad=0.05", facecolor="#c0c0c0", edgecolor="#e8e8e8", lw=2
    )
    ax.add_patch(spoon_body)
    handle = mpatches.FancyBboxPatch(
        (spoon_x + 0.35, spoon_y - 0.06), 0.55, 0.12,
        boxstyle="round,pad=0.02", facecolor="#a8a8a8", edgecolor="#d0d0d0", lw=1.5
    )
    ax.add_patch(handle)
    ax.text(spoon_x + 0.1, 1.2, "1 teaspoon\nof neutron star", ha="center",
            color="#d0d8e8", fontsize=11, fontweight="bold")

    # Equals sign
    ax.text(5, 2.3, "=", ha="center", va="center", color="#ffd166",
            fontsize=36, fontweight="bold")

    # Mount Everest silhouette
    mountain_x = np.array([6.2, 7.0, 7.5, 8.0, 8.6, 9.2])
    mountain_y = np.array([1.0, 2.2, 3.6, 2.8, 3.2, 1.0])
    ax.fill(mountain_x, mountain_y, color="#5a6b4a", ec="#8faa7a", lw=2, zorder=3)
    snow = np.array([7.3, 7.5, 7.7])
    snow_y = np.array([3.0, 3.6, 3.0])
    ax.fill(snow, snow_y, color="#f0f4f8", ec="#d0d8e0", lw=1, zorder=4)
    ax.text(7.7, 0.7, "Mount Everest\n~6 billion tons", ha="center",
            color="#a8c4a0", fontsize=11, fontweight="bold")

    # Weight label
    txt = ax.text(5, 0.25, "That's heavier than every human on Earth — combined!",
                  ha="center", color="#8899aa", fontsize=9, style="italic")

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf


def make_neutron_star_hero_image():
    fig, ax = plt.subplots(figsize=(3.2, 3.2), facecolor="#0a0e1a")
    ax.set_facecolor("#0a0e1a")
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.axis("off")

    draw_starfield(ax, n_stars=90)

    # Accretion disk
    theta = np.linspace(0, 2 * np.pi, 200)
    for r, alpha, col in [(0.95, 0.25, "#ff6b9d"), (0.75, 0.35, "#c77dff"), (0.55, 0.45, "#4cc9f0")]:
        ax.plot(r * np.cos(theta), r * 0.25 * np.sin(theta), color=col, alpha=alpha, lw=3)

    # Core
    core = plt.Circle((0, 0), 0.22, color="#ff2d6a", ec="#ffb3cc", lw=2, zorder=5)
    ax.add_patch(core)
    glow = plt.Circle((0, 0), 0.45, color="#ff6b9d", alpha=0.2, zorder=4)
    ax.add_patch(glow)

    # Magnetic field lines
    for phase in [0, math.pi / 3, 2 * math.pi / 3]:
        t = np.linspace(-0.9, 0.9, 50)
        bx = 0.5 * np.sin(2 * np.pi * t + phase)
        by = t
        ax.plot(bx, by, color="#4cc9f0", alpha=0.5, lw=1.2, zorder=3)

    ax.text(0, -1.05, "Neutron Star", ha="center", color="white",
            fontsize=13, fontweight="bold",
            path_effects=[pe.withStroke(linewidth=3, foreground="#0a0e1a")])

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf


def draw_cosmic_background(c):
    # Deep space gradient via layered rectangles
    steps = 40
    for i in range(steps):
        t = i / steps
        r = 0.02 + t * 0.04
        g = 0.03 + t * 0.06
        b = 0.10 + t * 0.18
        c.setFillColorRGB(r, g, b)
        c.rect(0, i * (PAGE_H / steps), PAGE_W, PAGE_H / steps + 1, fill=1, stroke=0)

    # Subtle nebula glow
    c.setFillColorRGB(0.35, 0.12, 0.45, alpha=0.12)
    c.circle(PAGE_W * 0.82, PAGE_H * 0.78, 120, fill=1, stroke=0)
    c.setFillColorRGB(0.08, 0.25, 0.55, alpha=0.10)
    c.circle(PAGE_W * 0.15, PAGE_H * 0.22, 90, fill=1, stroke=0)

    # Scattered stars
    rng = np.random.default_rng(7)
    for _ in range(55):
        x = rng.uniform(0.04, 0.96) * PAGE_W
        y = rng.uniform(0.04, 0.96) * PAGE_H
        s = rng.uniform(0.4, 1.6)
        c.setFillColorRGB(1, 1, 1, alpha=rng.uniform(0.25, 0.85))
        c.circle(x, y, s, fill=1, stroke=0)


def build_pdf():
    hero = make_neutron_star_hero_image()
    size_img = make_size_comparison_image()
    mass_img = make_mass_comparison_image()

    c = canvas.Canvas(OUTPUT_PATH, pagesize=letter)

    draw_cosmic_background(c)

    # Header band
    c.setFillColor(colors.HexColor("#1a1035"))
    c.roundRect(0.45 * inch, PAGE_H - 1.15 * inch, PAGE_W - 0.9 * inch, 0.72 * inch, 10, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#7b4dff"))
    c.setLineWidth(1.5)
    c.roundRect(0.45 * inch, PAGE_H - 1.15 * inch, PAGE_W - 0.9 * inch, 0.72 * inch, 10, fill=0, stroke=1)

    c.setFillColor(colors.HexColor("#ffd166"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(0.7 * inch, PAGE_H - 0.72 * inch, "ASTROPHYSICS FUN FACT")

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(0.7 * inch, PAGE_H - 1.02 * inch, "The Incredible Density of Neutron Stars")

    # Hero image
    c.drawImage(ImageReader(hero), 0.55 * inch, PAGE_H - 3.55 * inch, width=2.35 * inch, height=2.35 * inch, mask='auto')

    # Main fact box
    fact_x = 3.1 * inch
    fact_y = PAGE_H - 3.55 * inch
    fact_w = PAGE_W - fact_x - 0.55 * inch
    fact_h = 2.35 * inch

    c.setFillColor(colors.HexColor("#12182b"))
    c.roundRect(fact_x, fact_y, fact_w, fact_h, 12, fill=1, stroke=0)
    c.setStrokeColor(colors.HexColor("#ff6b9d"))
    c.setLineWidth(2)
    c.roundRect(fact_x, fact_y, fact_w, fact_h, 12, fill=0, stroke=1)

    c.setFillColor(colors.HexColor("#ff6b9d"))
    c.setFont("Helvetica-Bold", 28)
    c.drawString(fact_x + 0.25 * inch, fact_y + fact_h - 0.55 * inch, "6 BILLION")

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(fact_x + 0.25 * inch, fact_y + fact_h - 0.85 * inch, "tons in a single teaspoon")

    c.setFillColor(colors.HexColor("#b8c5d9"))
    c.setFont("Helvetica", 11)
    text = (
        "A neutron star is so dense that a teaspoon of its material "
        "would weigh about 6 billion tons on Earth — roughly the mass "
        "of Mount Everest."
    )
    text_obj = c.beginText(fact_x + 0.25 * inch, fact_y + fact_h - 1.25 * inch)
    text_obj.setFont("Helvetica", 11)
    text_obj.setFillColor(colors.HexColor("#b8c5d9"))
    text_obj.setLeading(14)
    for line in [
        "A neutron star is so dense that a teaspoon of its",
        "material would weigh about 6 billion tons on Earth —",
        "roughly the mass of Mount Everest.",
    ]:
        text_obj.textLine(line)
    c.drawText(text_obj)

    c.setFillColor(colors.HexColor("#4cc9f0"))
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(
        fact_x + 0.25 * inch,
        fact_y + 0.35 * inch,
        "Protons + electrons merge into neutrons under extreme gravity",
    )

    # Comparison visuals
    c.drawImage(ImageReader(size_img), 0.55 * inch, 1.55 * inch, width=3.55 * inch, height=1.45 * inch, mask='auto')
    c.drawImage(ImageReader(mass_img), 4.35 * inch, 1.55 * inch, width=3.55 * inch, height=1.45 * inch, mask='auto')

    # Footer stats
    c.setFillColor(colors.HexColor("#1a1035"))
    c.roundRect(0.55 * inch, 0.45 * inch, PAGE_W - 1.1 * inch, 0.85 * inch, 8, fill=1, stroke=0)

    stats = [
        ("12 mi", "diameter"),
        ("1.4× Sun", "typical mass"),
        ("10¹⁴ g/cm³", "density"),
        ("City-sized", "stellar remnant"),
    ]
    slot_w = (PAGE_W - 1.1 * inch) / 4
    for i, (val, label) in enumerate(stats):
        cx = 0.55 * inch + slot_w * i + slot_w / 2
        c.setFillColor(colors.HexColor("#ffd166"))
        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(cx, 0.95 * inch, val)
        c.setFillColor(colors.HexColor("#8899aa"))
        c.setFont("Helvetica", 9)
        c.drawCentredString(cx, 0.72 * inch, label)

    c.showPage()
    c.save()
    print(f"Created: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_pdf()
