"""State of the simulated world and its passage of time."""

from collections.abc import Mapping
from types import MappingProxyType

from uavsim.geometry.position import Position
from uavsim.terrain.model import Terrain
from uavsim.utils.clamping import clamp_magnitude
from uavsim.utils.validation import require_positive_values
from uavsim.vehicles.base.vehicle import Vehicle


class World:
    """Everything that exists in the simulation."""

    def __init__(
        self,
        terrain: Terrain,
        vehicles: Mapping[str, Vehicle],
        time_step: float = 0.01,  # ADR-0002
    ) -> None:
        """Put the vehicles on the terrain.

        Args:
            terrain: Ground of the world.
            vehicles: Vehicles by their names.
            time_step: Time that passes in one step, in seconds.

        Raises:
            ValueError: If a vehicle starts off the terrain or under the ground, or the
                time step is not positive.
        """
        require_positive_values(time_step=time_step)
        for name, vehicle in vehicles.items():
            position = vehicle.transform.position
            ground = terrain.height(position.x, position.y)
            if position.z < ground:
                msg = (
                    f"{name} must start above the ground ({ground} m), "
                    f"got {position.z} m"
                )
                raise ValueError(msg)
        self._terrain = terrain
        self._vehicles = MappingProxyType(dict(vehicles))
        self._time_step = time_step

    @property
    def terrain(self) -> Terrain:
        """Ground of the world."""
        return self._terrain

    @property
    def vehicles(self) -> Mapping[str, Vehicle]:
        """Vehicles by their names."""
        return self._vehicles

    @property
    def time_step(self) -> float:
        """Time that passes in one step, in seconds."""
        return self._time_step

    def step(self, count: int = 1) -> None:
        """Move the world forward; vehicles keep their last commands all that time.

        Args:
            count: Number of time steps, such as the steps between two decisions of an
                agent.

        Raises:
            ValueError: If the number of steps is lower than 1.
        """
        if count < 1:
            msg = f"count must be at least 1, got {count}"
            raise ValueError(msg)
        for _ in range(count):
            for vehicle in self._vehicles.values():
                vehicle.step(self._time_step)
                self._stop_at_obstacles(vehicle)

    def _stop_at_obstacles(self, vehicle: Vehicle) -> None:
        position = vehicle.transform.position
        x = clamp_magnitude(position.x, self._terrain.size_x / 2)
        y = clamp_magnitude(position.y, self._terrain.size_y / 2)
        allowed = Position(x, y, max(position.z, self._terrain.height(x, y)))
        if allowed != position:
            vehicle.stop_at(allowed)
