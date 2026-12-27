"""State of the simulated world."""

from dataclasses import dataclass

from uavsim.terrain.model import Terrain


@dataclass(frozen=True)
class World:
    """Everything that exists in the simulation.

    Attributes:
        terrain: Ground of the world.
    """

    terrain: Terrain
