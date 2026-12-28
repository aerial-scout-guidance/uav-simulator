"""Random terrain."""

from typing import override

from uavsim.terrain.generators.base import TerrainGenerator
from uavsim.terrain.model import Terrain


class ProceduralGenerator(TerrainGenerator):
    """Creates a random terrain; not available yet."""

    @override
    def generate(self) -> Terrain:
        raise NotImplementedError
