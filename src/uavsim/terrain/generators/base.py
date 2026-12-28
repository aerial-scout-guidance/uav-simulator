"""Interface shared by all terrain generators."""

from abc import abstractmethod
from typing import Protocol

from uavsim.terrain.model import Terrain


class TerrainGenerator(Protocol):
    """Way to create a terrain; its settings are given in the constructor."""

    @abstractmethod
    def generate(self) -> Terrain:
        """Create the terrain.

        Returns:
            New terrain.

        Raises:
            NotImplementedError: If the generator does not define this method.
        """
        raise NotImplementedError
