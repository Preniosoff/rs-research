"""Generate the 3D Lorenz attractor figure for the R&S Home page."""

import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

from common import PALETTE, apply_dark_style, save_figure


def lorenz_rhs(_t: float, state: np.ndarray, sigma: float = 10.0, rho: float = 28.0, beta: float = 8.0 / 3.0) -> list[float]:
    x, y, z = state
    return [
        sigma * (y - x),
        x * (rho - z) - y,
        x * y - beta * z,
    ]


def generate() -> None:
    apply_dark_style()

    t_span = (0.0, 48.0)
    t_eval = np.linspace(0.0, 48.0, 7200)
    initial_states = [
        np.array([1.0, 1.0, 1.0]),
        np.array([1.0 + 1e-3, 1.0, 1.0]),
        np.array([-1.0, -1.0, 1.05]),
    ]
    colors = [PALETTE["text"], PALETTE["physics"], PALETTE["muted"]]
    alphas = [0.85, 0.55, 0.32]
    widths = [0.85, 0.65, 0.55]

    fig = plt.figure(figsize=(8.0, 6.0))
    fig.patch.set_facecolor(PALETTE["bg"])
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor(PALETTE["bg"])

    for y0, color, alpha, lw in zip(initial_states, colors, alphas, widths):
        sol = solve_ivp(lorenz_rhs, t_span, y0, t_eval=t_eval, rtol=1e-8, atol=1e-10)
        x, y, z = sol.y
        # Discard initial transient
        s = 250
        ax.plot(x[s:], y[s:], z[s:], color=color, alpha=alpha, linewidth=lw)
        if color == PALETTE["text"]:
            # Subtle projection shadow on z=0 plane
            ax.plot(x[s:], y[s:], np.zeros_like(z[s:]), color=PALETTE["border"], alpha=0.35, linewidth=0.4)

    ax.view_init(elev=21, azim=-58)
    ax.set_xlim(-22, 22)
    ax.set_ylim(-28, 28)
    ax.set_zlim(0, 52)
    ax.set_axis_off()
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    save_figure(fig, "home-lorenz-manifold", dpi=220, transparent=True)


if __name__ == "__main__":
    generate()
