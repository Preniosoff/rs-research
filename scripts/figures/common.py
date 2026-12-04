"""Shared matplotlib and export utilities for R&S scientific figures."""

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parents[2]
FIGURES_DIR = ROOT_DIR / "assets" / "figures"

PALETTE = {
    "bg": "#09090B",
    "surface": "#111113",
    "text": "#F4F4F5",
    "secondary": "#A1A1AA",
    "muted": "#71717A",
    "border": "#27272A",
    "energy": "#9BBE9D",
    "physics": "#91AFCB",
    "math": "#B2A3CE",
    "climate": "#83B9B3",
    "engine": "#C4C8D0",
}


def apply_dark_style() -> None:
    """Apply clean publication-grade dark styling to matplotlib."""
    mpl.rcParams.update(
        {
            "figure.facecolor": PALETTE["surface"],
            "axes.facecolor": PALETTE["surface"],
            "savefig.facecolor": PALETTE["surface"],
            "savefig.edgecolor": PALETTE["surface"],
            "text.color": PALETTE["text"],
            "axes.labelcolor": PALETTE["secondary"],
            "axes.edgecolor": PALETTE["border"],
            "axes.linewidth": 0.8,
            "xtick.color": PALETTE["muted"],
            "ytick.color": PALETTE["muted"],
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "axes.labelsize": 9.5,
            "axes.titlesize": 10.5,
            "grid.color": PALETTE["border"],
            "grid.linewidth": 0.6,
            "grid.alpha": 0.55,
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "DejaVu Sans", "Helvetica Neue", "Arial"],
            "mathtext.fontset": "stixsans",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def make_cmap(name: str, colors: list[str]) -> LinearSegmentedColormap:
    """Create a smooth perceptual dark-ground colormap."""
    return LinearSegmentedColormap.from_list(name, colors, N=256)


def save_figure(fig: plt.Figure, stem: str, *, dpi: int = 220, transparent: bool = False) -> tuple[Path, Path]:
    """Save figure as high-resolution PNG and optimized WebP."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    png_path = FIGURES_DIR / f"{stem}.png"
    webp_path = FIGURES_DIR / f"{stem}.webp"

    save_kwargs = {"dpi": dpi, "bbox_inches": "tight", "pad_inches": 0.18}
    if transparent:
        save_kwargs["transparent"] = True
    else:
        save_kwargs["facecolor"] = fig.get_facecolor()

    fig.savefig(png_path, **save_kwargs)
    plt.close(fig)

    with Image.open(png_path) as img:
        img.save(webp_path, format="WEBP", quality=88, method=6)

    print(f"Generated {png_path.name} ({png_path.stat().st_size // 1024} KB) & {webp_path.name} ({webp_path.stat().st_size // 1024} KB)")
    return png_path, webp_path
