"""Generate numerical and analytical figures for R&S Energy."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from common import PALETTE, apply_dark_style, make_cmap, save_figure


def fig_heat_diffusion() -> None:
    """2D steady-state heat conduction with internal heated finned obstacles solved via Jacobi/SOR."""
    nx, ny = 220, 130
    T = np.zeros((ny, nx), dtype=float)

    # Geometry: hot finned core obstacles (normalized domain 1.7 x 1.0)
    mask_hot = np.zeros_like(T, dtype=bool)
    # Central manifold spine + 4 staggered conductive fins
    mask_hot[60:70, 35:155] = True
    for x0 in (52, 82, 112, 142):
        mask_hot[34:96, x0:x0 + 6] = True

    # Left inlet cold Dirichlet (T=0), top/bottom adiabatic, right outflow zero-gradient
    T[mask_hot] = 1.0
    omega = 1.88
    for _ in range(950):
        T_old = T.copy()
        for i in range(1, ny - 1):
            for j in range(1, nx - 1):
                if not mask_hot[i, j]:
                    T[i, j] = (1 - omega) * T[i, j] + 0.25 * omega * (
                        T[i + 1, j] + T[i - 1, j] + T[i, j + 1] + T[i, j - 1]
                    )
        # Boundary conditions
        T[:, 0] = 0.0
        T[:, -1] = T[:, -2]
        T[0, :] = 0.15 * T[1, :]
        T[-1, :] = 0.15 * T[-2, :]
        T[mask_hot] = 1.0
        if np.max(np.abs(T - T_old)) < 1e-5:
            break

    fig, ax = plt.subplots(figsize=(8.0, 4.7))
    cmap = make_cmap("energy_heat", [PALETTE["surface"], "#1F3027", "#486B56", PALETTE["energy"], PALETTE["text"]])
    x = np.linspace(0.0, 1.7, nx)
    y = np.linspace(0.0, 1.0, ny)
    im = ax.imshow(T, extent=[0, 1.7, 0, 1.0], origin="lower", cmap=cmap, aspect="auto", vmin=0.0, vmax=1.0)
    ax.contour(x, y, T, levels=np.linspace(0.15, 0.9, 7), colors=PALETTE["text"], linewidths=0.45, alpha=0.42)

    # Highlight solid fin geometry cleanly
    solid_overlay = np.ma.masked_where(~mask_hot, np.ones_like(T))
    ax.imshow(solid_overlay, extent=[0, 1.7, 0, 1.0], origin="lower", cmap=make_cmap("solid", ["#27272A", "#27272A"]), aspect="auto")

    cbar = fig.colorbar(im, ax=ax, fraction=0.028, pad=0.03)
    cbar.set_label(r"Normalized temperature $\theta = (T - T_\infty)/(T_s - T_\infty)$", fontsize=8.5, color=PALETTE["secondary"])
    cbar.outline.set_edgecolor(PALETTE["border"])
    cbar.ax.tick_params(colors=PALETTE["muted"], labelsize=8)

    ax.set_xlabel(r"Axial coordinate $x / H$")
    ax.set_ylabel(r"Transverse coordinate $y / H$")
    ax.set_title("2D Heat Diffusion Field Around Finned Solid Core (SOR Finite Difference)", loc="left", pad=10)
    save_figure(fig, "energy-heat-diffusion")


def fig_channel_streamlines() -> None:
    """Potential + viscous-wake approximation streamlines around staggered cylindrical exchanger pins."""
    nx, ny = 260, 160
    x = np.linspace(-2.2, 2.8, nx)
    y = np.linspace(-1.3, 1.3, ny)
    X, Y = np.meshgrid(x, y)

    # Superposition of uniform flow U0=1 and doublets at staggered pin centers
    U0 = 1.0
    u = np.full_like(X, U0)
    v = np.zeros_like(Y)
    pins = [(-0.85, 0.42, 0.24), (-0.85, -0.42, 0.24), (0.15, 0.0, 0.28), (1.15, 0.42, 0.24), (1.15, -0.42, 0.24)]

    mask = np.zeros_like(X, dtype=bool)
    for cx, cy, R in pins:
        dx = X - cx
        dy = Y - cy
        r2 = np.maximum(dx**2 + dy**2, (R * 0.75) ** 2)
        r4 = r2**2
        # Doublet perturbation
        u -= U0 * (R**2) * (dx**2 - dy**2) / r4
        v -= U0 * (R**2) * (2.0 * dx * dy) / r4
        mask |= (dx**2 + dy**2) <= R**2

    speed = np.sqrt(u**2 + v**2)
    speed = np.ma.masked_where(mask, speed)

    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    cmap = make_cmap("energy_flow", [PALETTE["surface"], "#192620", "#3D5B4A", PALETTE["energy"]])
    ax.imshow(speed, extent=[x[0], x[-1], y[0], y[-1]], origin="lower", cmap=cmap, aspect="auto", alpha=0.55, vmin=0.0, vmax=2.0)

    u_m = np.where(mask, 0.0, u)
    v_m = np.where(mask, 0.0, v)
    ax.streamplot(x, y, u_m, v_m, density=1.55, color=PALETTE["text"], linewidth=0.72, arrowsize=0.75, arrowstyle="-|>")

    for cx, cy, R in pins:
        circ = plt.Circle((cx, cy), R, facecolor=PALETTE["bg"], edgecolor=PALETTE["energy"], linewidth=1.2, zorder=5)
        ax.add_patch(circ)

    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(y[0], y[-1])
    ax.set_xlabel(r"Streamwise coordinate $x / D$")
    ax.set_ylabel(r"Cross-stream coordinate $y / D$")
    ax.set_title("Idealized Laminar Streamlines Across Staggered Exchanger Array", loc="left", pad=10)
    save_figure(fig, "energy-channel-streamlines")


def fig_exchanger_section() -> None:
    """Analytical counter-flow epsilon-NTU temperature profiles with schematic channel cross-section."""
    xi = np.linspace(0.0, 1.0, 300)
    ntu = 2.4
    Cr = 0.68  # C_min / C_max
    # Analytical counter-flow normalized temperatures (hot fluid = C_min, cold fluid = C_max)
    denom = 1.0 - Cr * np.exp(-ntu * (1.0 - Cr))
    eps = (1.0 - np.exp(-ntu * (1.0 - Cr))) / denom

    # Normalized temperatures theta in [0, 1] where theta_h(0)=1, theta_c(1)=0
    exp_term = np.exp(-ntu * (1.0 - Cr) * xi)
    theta_h = (exp_term - Cr * np.exp(-ntu * (1.0 - Cr))) / denom
    theta_c = Cr * (exp_term - np.exp(-ntu * (1.0 - Cr))) / denom

    fig, (ax_geo, ax_prof) = plt.subplots(
        2, 1, figsize=(8.0, 5.0), gridspec_kw={"height_ratios": [1.0, 2.2]}, sharex=True
    )

    # Top panel: theoretical counter-flow cross-section geometry
    ax_geo.set_facecolor(PALETTE["surface"])
    ax_geo.add_patch(Rectangle((0.0, 0.56), 1.0, 0.34, facecolor="#1F2E26", edgecolor=PALETTE["border"], linewidth=0.8))
    ax_geo.add_patch(Rectangle((0.0, 0.10), 1.0, 0.34, facecolor="#151D24", edgecolor=PALETTE["border"], linewidth=0.8))
    # Conductive separating wall + internal fin array
    ax_geo.add_patch(Rectangle((0.0, 0.44), 1.0, 0.12, facecolor=PALETTE["border"], edgecolor="none"))
    for fx in np.linspace(0.06, 0.94, 15):
        ax_geo.plot([fx, fx], [0.22, 0.78], color=PALETTE["energy"], linewidth=0.9, alpha=0.55)
    ax_geo.annotate("", xy=(0.94, 0.73), xytext=(0.24, 0.73), arrowprops=dict(arrowstyle="->", color=PALETTE["text"], lw=1.0))
    ax_geo.annotate("", xy=(0.06, 0.27), xytext=(0.74, 0.27), arrowprops=dict(arrowstyle="->", color=PALETTE["energy"], lw=1.0))
    ax_geo.text(0.02, 0.73, r"Hot stream ($C_{\min}$)", va="center", fontsize=8.5, color=PALETTE["text"])
    ax_geo.text(0.98, 0.27, r"Cold stream ($C_{\max}$)", va="center", ha="right", fontsize=8.5, color=PALETTE["energy"])
    ax_geo.set_ylim(0, 1)
    ax_geo.set_yticks([])
    ax_geo.spines["left"].set_visible(False)
    ax_geo.spines["bottom"].set_visible(False)
    ax_geo.tick_params(bottom=False)
    ax_geo.set_title(rf"Theoretical Counter-Flow Exchanger Section & Temperature Profiles ($\mathrm{{NTU}}={ntu:.1f},\ C_r={Cr:.2f},\ \varepsilon={eps:.2f}$)", loc="left", pad=10)

    # Bottom panel: temperature profiles
    ax_prof.plot(xi, theta_h, color=PALETTE["text"], linewidth=1.8, label=r"Hot stream $\theta_h(x/L)$")
    ax_prof.plot(xi, theta_c, color=PALETTE["energy"], linewidth=1.8, label=r"Cold stream $\theta_c(x/L)$")
    ax_prof.fill_between(xi, theta_c, theta_h, color=PALETTE["energy"], alpha=0.08)
    ax_prof.grid(True, linestyle="--", alpha=0.4)
    ax_prof.set_xlim(0, 1)
    ax_prof.set_ylim(-0.04, 1.06)
    ax_prof.set_xlabel(r"Normalized axial position $x / L$")
    ax_prof.set_ylabel(r"Normalized temperature $\theta$")
    ax_prof.legend(frameon=False, loc="upper right", fontsize=8.5)

    fig.tight_layout(h_pad=1.0)
    save_figure(fig, "energy-exchanger-section")


def fig_pareto_tradeoff() -> None:
    """Explicit analytical model: thermal effectiveness vs dimensionless pressure drop across fin pitch."""
    # Parameter sweep: non-dimensional channel density / fin compactness parameter s in [0.4, 4.5]
    s = np.linspace(0.45, 4.5, 250)
    Cr_values = [0.4, 0.7, 1.0]
    styles = [
        (PALETTE["energy"], "-", 1.9, r"$C_r = 0.40$"),
        (PALETTE["text"], "-", 1.5, r"$C_r = 0.70$"),
        (PALETTE["muted"], "--", 1.3, r"$C_r = 1.00$ (balanced)"),
    ]

    # Explicit analytical correlation:
    # NTU(s) = 0.85 * s**0.82 ; dimensionless pressure drop dP* = 0.12 * s**2.15
    ntu = 0.85 * (s**0.82)
    dp_norm = 0.12 * (s**2.15)

    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    for Cr, (color, ls, lw, label) in zip(Cr_values, styles):
        if abs(Cr - 1.0) < 1e-9:
            eps = ntu / (1.0 + ntu)
        else:
            eps = (1.0 - np.exp(-ntu * (1.0 - Cr))) / (1.0 - Cr * np.exp(-ntu * (1.0 - Cr)))
        ax.plot(dp_norm, eps, color=color, linestyle=ls, linewidth=lw, label=label)

    # Mark diminishing-returns transition knee on Cr=0.70
    idx_knee = np.argmin(np.abs(s - 2.3))
    ntu_k = ntu[idx_knee]
    eps_k = (1.0 - np.exp(-ntu_k * 0.3)) / (1.0 - 0.7 * np.exp(-ntu_k * 0.3))
    ax.scatter([dp_norm[idx_knee]], [eps_k], color=PALETTE["energy"], s=36, zorder=6)
    ax.annotate(
        "Diminishing thermal return\nrelative to pumping penalty",
        xy=(dp_norm[idx_knee], eps_k),
        xytext=(dp_norm[idx_knee] + 0.55, eps_k - 0.16),
        color=PALETTE["secondary"],
        fontsize=8.2,
        arrowprops=dict(arrowstyle="->", color=PALETTE["muted"], lw=0.8),
    )

    ax.grid(True, linestyle="--", alpha=0.4)
    ax.set_xlim(0.0, 3.2)
    ax.set_ylim(0.25, 0.96)
    ax.set_xlabel(r"Dimensionless pressure drop $\Delta p / \Delta p_{\mathrm{ref}}$")
    ax.set_ylabel(r"Thermal effectiveness $\varepsilon$")
    ax.set_title("Explicit Analytical Trade-Off: Effectiveness vs. Hydraulic Resistance", loc="left", pad=10)
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    save_figure(fig, "energy-pareto-tradeoff")


def generate() -> None:
    apply_dark_style()
    fig_heat_diffusion()
    fig_channel_streamlines()
    fig_exchanger_section()
    fig_pareto_tradeoff()


if __name__ == "__main__":
    generate()
