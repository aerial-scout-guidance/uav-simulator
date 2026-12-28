"""Movement of the kinematic point."""

import math
from typing import override

from uavsim.geometry.orientation import Orientation
from uavsim.geometry.position import Position
from uavsim.geometry.transform import Transform
from uavsim.utils.clamping import clamp_magnitude
from uavsim.vehicles.base.control_input import ControlInput
from uavsim.vehicles.base.vehicle import Vehicle
from uavsim.vehicles.base.velocity_limits import VelocityLimits
from uavsim.vehicles.kinematic_point.command import KinematicPointCommand


class KinematicPoint(Vehicle):
    """Simple stand-in for a real vehicle.

    It has no mass: it reaches the requested velocity at once and never tilts.
    """

    def __init__(
        self, position: Position, heading: float, limits: VelocityLimits
    ) -> None:
        """Place the point at rest.

        Args:
            position: Place in the world.
            heading: Direction of the nose in radians; 0 is east, positive values turn
                left.
            limits: Highest speeds; faster commands are reduced to them.
        """
        self._position = position
        self._heading = heading
        self._limits = limits
        self._command = KinematicPointCommand()

    @property
    @override
    def transform(self) -> Transform:
        return Transform(self._position, Orientation.from_heading(self._heading))

    @override
    def steer(self, control_input: ControlInput) -> None:
        self.set_command(
            KinematicPointCommand(
                forward=control_input.forward * self._limits.horizontal,
                left=control_input.left * self._limits.horizontal,
                up=control_input.up * self._limits.vertical,
                yaw_rate=control_input.turn_left * self._limits.yaw_rate,
            )
        )

    def set_command(self, command: KinematicPointCommand) -> None:
        """Set the exact velocity to keep until the next command.

        Args:
            command: Requested velocity.
        """
        limits = self._limits
        self._command = KinematicPointCommand(
            forward=clamp_magnitude(command.forward, limits.horizontal),
            left=clamp_magnitude(command.left, limits.horizontal),
            up=clamp_magnitude(command.up, limits.vertical),
            yaw_rate=clamp_magnitude(command.yaw_rate, limits.yaw_rate),
        )

    @override
    def step(self, duration: float) -> None:
        command = self._command
        cos_heading, sin_heading = math.cos(self._heading), math.sin(self._heading)
        velocity_x = command.forward * cos_heading - command.left * sin_heading
        velocity_y = command.forward * sin_heading + command.left * cos_heading
        self._position = Position(
            x=self._position.x + velocity_x * duration,
            y=self._position.y + velocity_y * duration,
            z=self._position.z + command.up * duration,
        )
        turned = self._heading + command.yaw_rate * duration
        self._heading = math.remainder(turned, math.tau)

    @override
    def stop_at(self, position: Position) -> None:
        self._position = position
