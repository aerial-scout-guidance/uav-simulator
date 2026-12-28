"""Terrain read from external data."""

from typing import override

from uavsim.terrain.generators.base import TerrainGenerator
from uavsim.terrain.model import Terrain


class ExternalDataGenerator(TerrainGenerator):
    """Creates a terrain from external data, such as a file; not available yet."""

    @override
    def generate(self) -> Terrain:
        raise NotImplementedError
