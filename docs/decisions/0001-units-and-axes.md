# ADR-0001. Units and axes

- **Date:** 2026-12-28
- **Issue:** #9
- **Source:** [ROS REP-103](https://www.ros.org/reps/rep-0103.html)

## Context

Papers and drone software use different axes and angles. Mixing them gives wrong results,
usually without any error.

## Decision

- **Units:** SI, angles in radians.
- **World:** `x` east, `y` north, `z` up (ENU).
- **Vehicle:** `forward`, `left`, `up` (FLU).
- **Heading:** 0 is east, positive values turn left.
- **Orientation:** unit quaternion `(x, y, z, w)` from the axes of the vehicle to the axes
  of the world.

This is the common choice in robotics, and height grows upwards, which is easy to read.
The other option was NED, used in aviation and by the PX4 autopilot.

## Consequences

- Data in other axes is converted where it enters or leaves the program. This will apply to
  the equations from papers and to PX4, if we ever fly a real drone.
- Heading is not a compass bearing, where 0 is north and values grow to the right.
- Changing this later would break recordings and trained agents.
