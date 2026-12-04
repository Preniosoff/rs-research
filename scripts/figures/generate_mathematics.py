"""Generate mathematical surfaces, complex plots, fractals, and optimization trajectories for R&S Mathematics."""

import numpy as np
import matplotlib.pyplot as plt

from common import PALETTE, apply_dark_style, make_cmap, save_figure


def fig_catenoid() -> None:
    """3D minimal surface (catenoid, mean curvature H = 0) with geodesic parameter lines."""
    u = np.linspace(0.0, 2.0 * np.pi, 72)
    v = np.linspace(-1.45, 1.45, 44)
    U, V = np.meshgrid(u, v)
    c = 0.85

    X = c * np.cosh(V / c) * np.cos(U)
    Y = c * np.cosh(V / c) * np.sin(U)
    Z = V

    fig = plt.figure(figsize=(7.6, 5.4))
    fig.patch.set_facecolor(PALETTE["surface"])
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(PALETTE["surface"])

    ax.plot_surface(
        X, Y, Z,
        color="#1E1B26",
        edgecolor=PALETTE["math"],
        linewidth=0.38,
        alpha=0.88,
        rcount=26,
        ccount=40,
        shade=False,
    )
    # Highlight waist geodesic (v=0) and two orthogonal meridian curves
    theta = np.linspace(0, 2 * np.pi, 200)
    ax.plot(c * np.cos(theta), c * np.sin(theta), np.zeros_like(theta), color=PALETTE["text"], linewidth=1.4)
    for u0 in (0.0, np.pi / 2):
        ax.plot(c * np.cosh(v / c) * np.cos(u0), c * np.cosh(v / c) * np.sin(u0), v, color=PALETTE["text"], linewidth=1.0, alpha=0.7)

    ax.view_init(elev=22, azim=34)
    ax.set_xlim(-2.4, 2.4)
    ax.set_ylim(-2.4, 2.4)
    ax.set_zlim(-1.6, 1.6)
    ax.set_axis_off()
    ax.set_title(r"Minimal Surface: Catenoid ($H = 0$, $x^2 + y^2 = c^2 \cosh^2(z/c)$)", loc="left", pad=8)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.02)
    save_figure(fig, "math-catenoid")


def fig_julia_set() -> None:
    """Smooth-colored Julia set for f(z) = z^2 + c, c = -0.7269 + 0.1889i."""
    w, h = 920, 620
    x = np.linspace(-1.55, 1.55, w)
    y = np.linspace(-1.05, 1.05, h)
    X, Y = np.meshgrid(x, y)
    Z = X + 1j * Y
    c = -0.7269 + 0.1889j

    max_iter = 160
    smooth = np.zeros(Z.shape, dtype=float)
    mask = np.ones(Z.shape, dtype=bool)

    for i in range(max_iter):
        Z[mask] = Z[mask] ** 2 + c
        escaped = mask & (np.abs(Z) > 4.0)
        if np.any(escaped):
            abs_z = np.abs(Z[escaped])
            smooth[escaped] = i + 1.0 - np.log2(np.log(abs_z))
            mask[escaped] = False

    # Interior points stay near deep surface; exterior smooth gradient into lavender accent
    norm_val = np.where(mask, 0.0, np.power(np.clip(smooth / 42.0, 0.0, 1.0), 0.72))

    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    cmap = make_cmap("math_julia", [PALETTE["bg"], "#1D1927", "#53486B", PALETTE["math"], PALETTE["text"]])
    ax.imshow(norm_val, extent=[x[0], x[-1], y[0], y[-1]], origin="lower", cmap=cmap, aspect="auto")
    ax.set_xlabel(r"$\mathrm{Re}(z)$")
    ax.set_ylabel(r"$\mathrm{Im}(z)$")
    ax.set_title(r"Filled Julia Set ($f_c(z) = z^2 + c,\ c = -0.7269 + 0.1889i$)", loc="left", pad=10)
    save_figure(fig, "math-julia-set")


def fig_complex_domain() -> None:
    """Modulus isolines and argument contours of meromorphic rational function f(z) = (z^3 - 1) / (z + 0.6i)."""
    nx, ny = 420, 320
    x = np.linspace(-2.0, 2.0, nx)
    y = np.linspace(-1.6, 1.6, ny)
    X, Y = np.meshgrid(x, y)
    Z = X + 1j * Y
    F = (Z**3 - 1.0) / (Z + 0.6j + 1e-12)
    log_mod = np.log1p(np.abs(F))
    phase = np.angle(F)

    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    cmap = make_cmap("math_complex", [PALETTE["bg"], "#1B1824", "#483E61", PALETTE["math"]])
    im = ax.imshow(np.clip(log_mod, 0.0, 2.8), extent=[x[0], x[-1], y[0], y[-1]], origin="lower", cmap=cmap, aspect="auto", alpha=0.85)
    ax.contour(x, y, log_mod, levels=np.linspace(0.25, 2.4, 9), colors=PALETTE["text"], linewidths=0.5, alpha=0.45)
    ax.contour(x, y, phase, levels=np.linspace(-np.pi, np.pi, 13)[1:-1], colors=PALETTE["math"], linewidths=0.45, linestyles=":", alpha=0.55)

    # Mark roots of z^3 = 1 and pole at z = -0.6i
    roots = [np.exp(2j * np.pi * k / 3.0) for k in range(3)]
    ax.scatter([r.real for r in roots], [r.imag for r in roots], color=PALETTE["text"], s=36, zorder=6, label="Zeros ($z^3=1$)")
    ax.scatter([0.0], [-0.6], facecolor=PALETTE["bg"], edgecolor=PALETTE["math"], s=48, linewidth=1.5, zorder=6, label="Pole ($z=-0.6i$)")

    cbar = fig.colorbar(im, ax=ax, fraction=0.028, pad=0.03)
    cbar.set_label(r"$\ln(1 + |f(z)|)$", fontsize=8.5, color=PALETTE["secondary"])
    cbar.outline.set_edgecolor(PALETTE["border"])
    cbar.ax.tick_params(colors=PALETTE["muted"], labelsize=8)

    ax.set_xlabel(r"$\mathrm{Re}(z)$")
    ax.set_ylabel(r"$\mathrm{Im}(z)$")
    ax.set_title(r"Complex Modulus & Phase Contours of $f(z) = (z^3 - 1)/(z + 0.6i)$", loc="left", pad=10)
    ax.legend(frameon=False, loc="upper left", fontsize=8.2)
    save_figure(fig, "math-complex-domain")


def fig_optimization_landscape() -> None:
    """Non-convex Rosenbrock valley comparing steepest gradient descent vs momentum trajectories."""
    def rosenbrock(x: float, y: float) -> float:
        return (1.0 - x) ** 2 + 12.0 * (y - x**2) ** 2

    def grad(x: float, y: float) -> np.ndarray:
        dx = -2.0 * (1.0 - x) - 48.0 * x * (y - x**2)
        dy = 24.0 * (y - x**2)
        return np.array([dx, dy])

    x = np.linspace(-1.6, 1.6, 320)
    y = np.linspace(-0.8, 2.2, 280)
    X, Y = np.meshgrid(x, y)
    Z = np.log1p(rosenbrock(X, Y))

    # Gradient descent (steepest)
    p_gd = np.array([-1.25, 1.55])
    traj_gd = [p_gd.copy()]
    lr_gd = 0.011
    for _ in range(180):
        p_gd = p_gd - lr_gd * grad(p_gd[0], p_gd[1])
        traj_gd.append(p_gd.copy())
    traj_gd = np.array(traj_gd)

    # Heavy-ball momentum
    p_m = np.array([-1.25, 1.55])
    vel = np.zeros(2)
    traj_m = [p_m.copy()]
    lr_m, beta = 0.008, 0.82
    for _ in range(180):
        vel = beta * vel - lr_m * grad(p_m[0], p_m[1])
        p_m = p_m + vel
        traj_m.append(p_m.copy())
    traj_m = np.array(traj_m)

    fig, ax = plt.subplots(figsize=(8.0, 4.9))
    cmap = make_cmap("math_opt", [PALETTE["surface"], "#1B1924", "#3B3450", PALETTE["math"]])
    ax.imshow(Z, extent=[x[0], x[-1], y[0], y[-1]], origin="lower", cmap=cmap, aspect="auto", alpha=0.65)
    ax.contour(x, y, Z, levels=np.linspace(0.15, 4.2, 12), colors=PALETTE["border"], linewidths=0.75)

    ax.plot(traj_gd[:, 0], traj_gd[:, 1], color=PALETTE["muted"], linewidth=1.35, linestyle="--", label="Steepest descent (180 steps)")
    ax.plot(traj_m[:, 0], traj_m[:, 1], color=PALETTE["text"], linewidth=1.7, label=r"Momentum ($\beta=0.82$, 180 steps)")
    ax.scatter([-1.25], [1.55], color=PALETTE["math"], s=38, zorder=6, label="Initial point $(-1.25, 1.55)$")
    ax.scatter([1.0], [1.0], color=PALETTE["text"], marker="+", s=95, linewidths=1.6, zorder=7, label="Global minimum $(1, 1)$")

    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.8, 2.2)
    ax.set_xlabel(r"Parameter $\theta_1$")
    ax.set_ylabel(r"Parameter $\theta_2$")
    ax.set_title(r"Optimization Trajectories on Curved Valley $L(\theta)=(1-\theta_1)^2 + 12(\theta_2-\theta_1^2)^2$", loc="left", pad=10)
    ax.legend(frameon=False, loc="lower right", fontsize=8.0)
    save_figure(fig, "math-optimization-landscape")


def generate() -> None:
    apply_dark_style()
    fig_catenoid()
    fig_julia_set()
    fig_complex_domain()
    fig_optimization_landscape()


if __name__ == "__main__":
    generate()
