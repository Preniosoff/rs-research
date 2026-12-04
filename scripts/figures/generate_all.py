"""Generate all R&S scientific figures into assets/figures/."""

import generate_home
import generate_energy
import generate_physics
import generate_mathematics
import generate_climate


def main() -> None:
    print("Generating R&S scientific figure library...")
    generate_home.generate()
    generate_energy.generate()
    generate_physics.generate()
    generate_mathematics.generate()
    generate_climate.generate()
    print("All figures generated successfully.")


if __name__ == "__main__":
    main()
