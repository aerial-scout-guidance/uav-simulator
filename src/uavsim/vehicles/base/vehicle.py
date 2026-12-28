"""Interface shared by all vehicles."""

from abc import abstractmethod
from typing import Protocol

from uavsim.geometry.position import Position
from uavsim.geometry.transform import Transform
from uavsim.vehicles.base.control_input import ControlInput


class Vehicle(Protocol):
    """Object that moves through the world according to its own physics."""

    @property
    @abstractmethod
    def transform(self) -> Transform:
        """Current position and orientation.

        Raises:
            NotImplementedError: If the vehicle does not define this property.
        """
        raise NotImplementedError

    @abstractmethod
    def steer(self, control_input: ControlInput) -> None:
        """Set how to fly until the next call.

        Args:
            control_input: Flight input, turned by the vehicle into its own command.

        Raises:
            NotImplementedError: If the vehicle does not define this method.
        """
        raise NotImplementedError

    @abstractmethod
    def step(self, duration: float) -> None:
        """Move freely, as the last command says; the world handles obstacles.

        Args:
            duration: Time of the movement in seconds.

        Raises:
            NotImplementedError: If the vehicle does not define this method.
        """
        raise NotImplementedError

    @abstractmethod
    def stop_at(self, position: Position) -> None:
        """React to an obstacle that did not let the vehicle go further.

        Args:
            position: Place where the obstacle stopped the vehicle.

        Raises:
            NotImplementedError: If the vehicle does not define this method.
        """
        raise NotImplementedError
