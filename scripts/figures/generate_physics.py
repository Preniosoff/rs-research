"""Generate analytical and numerical figures for R&S Physics."""

import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import eval_hermite
import matplotlib.pyplot as plt

from common import PALETTE, apply_dark_style, make_cmap, save_figure


def fig_harmonic_oscillator() -> None:
    """Quantum harmonic oscillator eigenstates psi_n(xi) and probability densities |psi_n(xi)|^2."""
    xi = np.linspace(-4.5, 4.5, 600)
    V = 0.5 * xi**2

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.8), sharey=True)

    # Left: wavefunctions psi_n shifted by E_n = n + 0.5
    # Right: probability densities |psi_n|^2 shifted by E_n = n + 0.5
    for ax in (ax1, ax2):
        ax.plot(xi, V, color=PALETTE["border"], linewidth=1.3, linestyle="--", label=r"$V(\xi)=\frac{1}{2}\xi^2$")

    levels = [0, 1, 2, 3, 4]
    colors = [PALETTE["physics"], PALETTE["text"], PALETTE["physics"], PALETTE["text"], PALETTE["physics"]]

    for n, color in zip(levels, colors):
        norm = 1.0 / math.sqrt((2.0**n) * math.factorial(n) * math.sqrt(math.pi))
        psi = norm * eval_hermite(n, xi) * np.exp(-0.5 * xi**2)
        E_n = n + 0.5
        amp = 0.78

        ax1.axhline(E_n, color=PALETTE["border"], linewidth=0.6, alpha=0.7)
        ax1.plot(xi, E_n + amp * psi, color=color, linewidth=1.35)
        ax1.text(-4.25, E_n + 0.1, rf"$n={n}$", fontsize=8, color=PALETTE["muted"])

        prob = psi**2
        ax2.axhline(E_n, color=PALETTE["border"], linewidth=0.6, alpha=0.7)
        ax2.fill_between(xi, E_n, E_n + 1.15 * prob, color=PALETTE["physics"], alpha=0.18)
        ax2.plot(xi, E_n + 1.15 * prob, color=color, linewidth=1.3)

    ax1.set_xlim(-4.5, 4.5)
    ax2.set_xlim(-4.5, 4.5)
    ax1.set_ylim(0.0, 5.4)
    ax1.set_xlabel(r"Dimensionless coordinate $\xi = x \sqrt{m\omega / \hbar}$")
    ax2.set_xlabel(r"Dimensionless coordinate $\xi$")
    ax1.set_ylabel(r"Energy $E_n / (\hbar\omega) = n + \frac{1}{2}$")
    ax1.set_title(r"Eigenfunctions $\psi_n(\xi)$", loc="left", pad=9)
    ax2.set_title(r"Probability Densities $|\psi_n(\xi)|^2$", loc="left", pad=9)

    fig.tight_layout(w_pad=1.6)
    save_figure(fig, "physics-harmonic-oscillator")


def fig_phase_portrait() -> None:
    """Nonlinear double-well Duffing oscillator phase portrait (undamped separatrix + damped trajectories)."""
    x = np.linspace(-1.85, 1.85, 36)
    v = np.linspace(-1.35, 1.35, 30)
    X, V = np.meshgrid(x, v)

    delta = 0.18
    U = V
    W = X - X**3 - delta * V

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    ax.streamplot(x, v, U, W, density=1.15, color=PALETTE["border"], linewidth=0.7, arrowsize=0.65)

    # Undamped homoclinic separatrix H(x, v) = v^2/2 - x^2/2 + x^4/4 = 0
    xs = np.linspace(-1.414, 1.414, 500)
    vs = np.sqrt(np.maximum(xs**2 - 0.5 * xs**4, 0.0))
    ax.plot(xs, vs, color=PALETTE["muted"], linestyle="--", linewidth=1.0, label="Undamped separatrix ($H=0$)")
    ax.plot(xs, -vs, color=PALETTE["muted"], linestyle="--", linewidth=1.0)

    def duffing(_t: float, state: np.ndarray) -> list[float]:
        xx, vv = state
        return [vv, xx - xx**3 - delta * vv]

    inits = [
        (np.array([1.55, 0.72]), PALETTE["physics"], 1.5, r"Trajectory converging to $x=+1$"),
        (np.array([-1.52, -0.68]), PALETTE["text"], 1.3, r"Trajectory converging to $x=-1$"),
        (np.array([0.08, 0.58]), PALETTE["physics"], 1.1, None),
        (np.array([-0.15, -0.52]), PALETTE["text"], 1.0, None),
    ]
    t_eval = np.linspace(0, 28, 1800)
    for y0, color, lw, label in inits:
        sol = solve_ivp(duffing, (0, 28), y0, t_eval=t_eval, rtol=1e-7, atol=1e-9)
        ax.plot(sol.y[0], sol.y[1], color=color, linewidth=lw, label=label)
        ax.scatter([y0[0]], [y0[1]], color=color, s=22, zorder=6)

    # Fixed points: saddle (0, 0) and stable spirals (-1, 0), (+1, 0)
    ax.scatter([-1.0, 1.0], [0.0, 0.0], color=PALETTE["physics"], s=42, zorder=7)
    ax.scatter([0.0], [0.0], facecolor=PALETTE["bg"], edgecolor=PALETTE["text"], s=42, linewidth=1.3, zorder=7)

    ax.set_xlim(-1.85, 1.85)
    ax.set_ylim(-1.35, 1.35)
    ax.set_xlabel(r"Generalized position $x$")
    ax.set_ylabel(r"Velocity $\dot{x}$")
    ax.set_title(r"Damped Duffing Oscillator Phase Portrait ($\ddot{x} + \delta\dot{x} - x + x^3 = 0,\ \delta=0.18$)", loc="left", pad=10)
    ax.legend(frameon=False, loc="upper right", fontsize=8.2)
    save_figure(fig, "physics-phase-portrait")


def fig_wave_propagation() -> None:
    """1D Gaussian wave packet scattering off a smooth potential barrier via split-step Fourier method."""
    N = 512
    L = 40.0
    dx = L / N
    x = np.linspace(-L / 2, L / 2, N, endpoint=False)
    k = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)

    # Potential barrier centered at x = 2.5
    V = 1.65 * np.exp(-((x - 2.5) ** 2) / (2.0 * 0.65**2))

    # Initial Gaussian wave packet moving right with k0 = 2.0
    x0 = -7.5
    sigma0 = 1.4
    k0 = 2.0
    psi = np.exp(-((x - x0) ** 2) / (4.0 * sigma0**2)) * np.exp(1j * k0 * x)
    psi /= np.sqrt(np.trapezoid(np.abs(psi) ** 2, x) if hasattr(np, "trapezoid") else np.trapz(np.abs(psi) ** 2, x))

    dt = 0.025
    steps = 360
    times = np.arange(steps) * dt
    prob_xt = np.zeros((steps, N))

    exp_V_half = np.exp(-0.5j * V * dt)
    exp_K = np.exp(-0.5j * (k**2) * dt)

    for s in range(steps):
        prob_xt[s] = np.abs(psi) ** 2
        psi = exp_V_half * psi
        psi = np.fft.ifft(exp_K * np.fft.fft(psi))
        psi = exp_V_half * psi

    fig, (ax_map, ax_snap) = plt.subplots(
        1, 2, figsize=(9.2, 4.6), gridspec_kw={"width_ratios": [1.35, 1.0]}
    )

    cmap = make_cmap("physics_wave", [PALETTE["surface"], "#192330", "#3B5978", PALETTE["physics"], PALETTE["text"]])
    ax_map.imshow(
        prob_xt,
        extent=[x[0], x[-1], times[0], times[-1]],
        origin="lower",
        aspect="auto",
        cmap=cmap,
        vmin=0.0,
        vmax=np.max(prob_xt) * 0.88,
    )
    ax_map.axvline(2.5, color=PALETTE["muted"], linestyle="--", linewidth=0.9, label="Barrier center ($x=2.5$)")
    ax_map.set_xlim(-15, 15)
    ax_map.set_xlabel(r"Spatial coordinate $x$")
    ax_map.set_ylabel(r"Dimensionless time $t$")
    ax_map.set_title(r"Space–Time Evolution $|\psi(x,t)|^2$", loc="left", pad=9)
    ax_map.legend(frameon=False, loc="upper left", fontsize=8.0)

    # Snapshots before, during, and after barrier interaction
    snaps = [(10, PALETTE["muted"], r"$t = 0.25$ (incident)"), (175, PALETTE["text"], r"$t = 4.38$ (interaction)"), (330, PALETTE["physics"], r"$t = 8.25$ (reflected & transmitted)")]
    for idx, color, label in snaps:
        ax_snap.plot(x, prob_xt[idx], color=color, linewidth=1.35, label=label)
    ax_snap.plot(x, 0.14 * V, color=PALETTE["border"], linestyle="--", linewidth=1.0, label=r"Scaled barrier $V(x)$")
    ax_snap.set_xlim(-15, 15)
    ax_snap.set_ylim(0.0, np.max(prob_xt) * 1.08)
    ax_snap.grid(True, linestyle="--", alpha=0.4)
    ax_snap.set_xlabel(r"Spatial coordinate $x$")
    ax_snap.set_ylabel(r"Probability density $|\psi|^2$")
    ax_snap.set_title("Wave Packet Splitting Across Barrier", loc="left", pad=9)
    ax_snap.legend(frameon=False, loc="upper right", fontsize=7.8)

    fig.tight_layout(w_pad=1.6)
    save_figure(fig, "physics-wave-propagation")


def generate() -> None:
    apply_dark_style()
    fig_harmonic_oscillator()
    fig_phase_portrait()
    fig_wave_propagation()


if __name__ == "__main__":
    generate()
