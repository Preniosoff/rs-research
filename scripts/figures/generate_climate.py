"""Generate idealized numerical and conceptual models for R&S Climate."""

import numpy as np
import matplotlib.pyplot as plt

from common import PALETTE, apply_dark_style, make_cmap, save_figure


def fig_advection_diffusion() -> None:
    """Idealized 2D advection-diffusion of a passive scalar tracer in a cellular shear flow."""
    nx, ny = 140, 140
    Lx, Ly = 2.0 * np.pi, 2.0 * np.pi
    dx = Lx / nx
    dy = Ly / ny
    x = np.linspace(0.0, Lx, nx, endpoint=False)
    y = np.linspace(0.0, Ly, ny, endpoint=False)
    X, Y = np.meshgrid(x, y)

    # Incompressible steady cellular + zonal flow: psi = sin(x)*sin(y) + 0.35*y
    u = -np.sin(X) * np.cos(Y) - 0.35
    v = np.cos(X) * np.sin(Y)

    # Initial Gaussian concentration tracer
    c = np.exp(-((X - 2.2) ** 2 + (Y - 3.6) ** 2) / (2.0 * 0.42**2))
    D = 0.015
    dt = 0.008
    steps = 280

    for _ in range(steps):
        # Upwind advection + central diffusion on periodic domain
        cx_p = (np.roll(c, -1, axis=1) - c) / dx
        cx_m = (c - np.roll(c, 1, axis=1)) / dx
        cy_p = (np.roll(c, -1, axis=0) - c) / dy
        cy_m = (c - np.roll(c, 1, axis=0)) / dy

        adv_x = np.where(u > 0, u * cx_m, u * cx_p)
        adv_y = np.where(v > 0, v * cy_m, v * cy_p)

        lap = (
            (np.roll(c, -1, axis=1) - 2.0 * c + np.roll(c, 1, axis=1)) / (dx**2)
            + (np.roll(c, -1, axis=0) - 2.0 * c + np.roll(c, 1, axis=0)) / (dy**2)
        )
        c = c + dt * (-(adv_x + adv_y) + D * lap)

    fig, ax = plt.subplots(figsize=(7.6, 5.1))
    cmap = make_cmap("climate_adv", [PALETTE["surface"], "#162625", "#356660", PALETTE["climate"], PALETTE["text"]])
    im = ax.imshow(c, extent=[0, Lx, 0, Ly], origin="lower", cmap=cmap, aspect="auto", vmin=0.0, vmax=np.max(c))
    ax.contour(x, y, c, levels=np.linspace(0.08, np.max(c) * 0.9, 6), colors=PALETTE["text"], linewidths=0.45, alpha=0.45)

    skip = 9
    ax.quiver(
        X[::skip, ::skip],
        Y[::skip, ::skip],
        u[::skip, ::skip],
        v[::skip, ::skip],
        color=PALETTE["muted"],
        alpha=0.55,
        scale=22,
        width=0.0022,
    )

    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.03)
    cbar.set_label(r"Normalized tracer concentration $c / c_0$", fontsize=8.5, color=PALETTE["secondary"])
    cbar.outline.set_edgecolor(PALETTE["border"])
    cbar.ax.tick_params(colors=PALETTE["muted"], labelsize=8)

    ax.set_xlabel(r"Zonal coordinate $x$")
    ax.set_ylabel(r"Meridional coordinate $y$")
    ax.set_title(r"Idealized 2D Advection–Diffusion Tracer Field ($\mathrm{Pe} \approx 230$, Periodic Domain)", loc="left", pad=10)
    save_figure(fig, "climate-advection-diffusion")


def fig_velocity_field() -> None:
    """Idealized mid-latitude Rossby-wave barotropic streamfunction and velocity field."""
    nx, ny = 200, 120
    x = np.linspace(0.0, 4.0 * np.pi, nx)
    y = np.linspace(-np.pi / 2, np.pi / 2, ny)
    X, Y = np.meshgrid(x, y)

    U_jet = 1.0
    A = 0.42
    # Streamfunction: zonal background jet + sinusoidal wave mode
    psi = -U_jet * Y + A * np.cos(1.5 * X) * np.cos(Y)
    u = U_jet + A * np.cos(1.5 * X) * np.sin(Y)
    v = -1.5 * A * np.sin(1.5 * X) * np.cos(Y)
    speed = np.sqrt(u**2 + v**2)

    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    cmap = make_cmap("climate_vel", [PALETTE["surface"], "#152322", "#315E59", PALETTE["climate"]])
    ax.imshow(speed, extent=[x[0], x[-1], y[0], y[-1]], origin="lower", cmap=cmap, aspect="auto", alpha=0.6)
    ax.contour(x, y, psi, levels=13, colors=PALETTE["text"], linewidths=0.8, alpha=0.75)

    sx, sy = 12, 9
    ax.quiver(X[::sy, ::sx], Y[::sy, ::sx], u[::sy, ::sx], v[::sy, ::sx], color=PALETTE["climate"], alpha=0.8, scale=20, width=0.0024)

    ax.set_xlabel(r"Dimensionless longitude $x / L$")
    ax.set_ylabel(r"Dimensionless latitude $y / L$")
    ax.set_title("Idealized Barotropic Wave Streamfunction & Velocity Field (Conceptual)", loc="left", pad=10)
    save_figure(fig, "climate-velocity-field")


def fig_radiative_balance() -> None:
    """Conceptual 0D/1-layer planetary radiative equilibrium curves vs albedo and emissivity."""
    sigma = 5.670374419e-8
    S0 = 1361.0
    alpha = np.linspace(0.15, 0.55, 220)

    emissivities = [
        (1.00, PALETTE["muted"], "--", 1.3, r"$\epsilon = 1.00$ (bare blackbody)"),
        (0.78, PALETTE["text"], "-", 1.5, r"$\epsilon = 0.78$"),
        (0.62, PALETTE["climate"], "-", 1.9, r"$\epsilon = 0.62$ (stronger longwave trapping)"),
    ]

    fig, ax = plt.subplots(figsize=(8.0, 4.7))
    for eps, color, ls, lw, label in emissivities:
        T_eq = ((1.0 - alpha) * S0 / (4.0 * eps * sigma)) ** 0.25
        ax.plot(alpha, T_eq, color=color, linestyle=ls, linewidth=lw, label=label)

    # Conceptual parametric uncertainty envelope around nominal alpha=0.30, eps=0.62
    a_nom = 0.30
    T_nom = ((1.0 - a_nom) * S0 / (4.0 * 0.62 * sigma)) ** 0.25
    ax.axvline(a_nom, color=PALETTE["border"], linestyle=":", linewidth=1.0)
    ax.scatter([a_nom], [T_nom], color=PALETTE["climate"], s=38, zorder=6)
    ax.annotate(
        "Nominal conceptual point\n" + rf"($\alpha=0.30,\ \epsilon=0.62 \Rightarrow T_{{\mathrm{{eq}}}}\approx {T_nom:.0f}\,\mathrm{{K}}$)",
        xy=(a_nom, T_nom),
        xytext=(0.355, 298),
        color=PALETTE["secondary"],
        fontsize=8.2,
        arrowprops=dict(arrowstyle="->", color=PALETTE["muted"], lw=0.8),
    )

    ax.grid(True, linestyle="--", alpha=0.4)
    ax.set_xlim(0.15, 0.55)
    ax.set_ylim(225, 315)
    ax.set_xlabel(r"Planetary Bond albedo $\alpha$")
    ax.set_ylabel(r"Equilibrium surface temperature $T_{\mathrm{eq}}$ (K)")
    ax.set_title(r"Conceptual Radiative Equilibrium Model: $(1-\alpha)S_0 / 4 = \epsilon \sigma T_{\mathrm{eq}}^4$", loc="left", pad=10)
    ax.legend(frameon=False, loc="lower left", fontsize=8.3)
    save_figure(fig, "climate-radiative-balance")


def generate() -> None:
    apply_dark_style()
    fig_advection_diffusion()
    fig_velocity_field()
    fig_radiative_balance()


if __name__ == "__main__":
    generate()
