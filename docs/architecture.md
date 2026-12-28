# Architecture

High-level design of the simulator: its main parts, how they depend on each other and
the rules that keep them apart. Details live in the docstrings, and the reasons behind the
main choices in [decision records](decisions/README.md).

> [!NOTE]
> The project is in development. This document describes its current state and near-term
> direction; modules and interfaces may still change.

## Overview

The project has two halves. The **simulation** describes the world and knows nothing
about how it is shown or who controls it. Everything else, such as the desktop
**viewer**, is built on top of it. This lets the same simulation run in a window for a
person and without one for training.

```mermaid
flowchart TB
    viewer["Viewer · WIP / proof of concept<br/>quick preview of the simulation"]
    learning["Learning<br/>agents and training, no window"]

    subgraph simulation["simulation · no graphics, input or learning"]
        world["World<br/>everything that exists in the simulation"]
        vehicles["Vehicle<br/>kinematic point, drone with real physics (planned)"]
        generators["TerrainGenerator<br/>Gaussian hill, procedural*, external data*"]
        terrain["Terrain<br/>height grid"]
    end

    world --> terrain
    world -->|moves| vehicles
    generators -->|creates| terrain
    viewer -->|builds and reads| simulation
    learning -.->|runs| simulation

    subgraph legend["Legend"]
        direction LR
        l1["In place"] ~~~ l2["WIP / PoC"] ~~~ l3["Planned"]
    end
    simulation ~~~ legend

    classDef ready fill:#d3f0dc,stroke:#2b8a4b,color:#10331d
    classDef wip fill:#ffe9b8,stroke:#b87a00,color:#402b00
    classDef planned fill:#eceff3,stroke:#6b7685,color:#2b323b,stroke-dasharray:5 4
    class world,vehicles,terrain,generators,l1 ready
    class viewer,l2 wip
    class learning,l3 planned
```

Arrows point from the part that uses another to the part being used. Classes marked
with \* exist but raise `NotImplementedError`.

The viewer is a quick proof of concept, made only to have some preview of the simulation.
It will be properly designed and implemented later, so it is not described here.

## Components

| Component | Responsibility |
| --- | --- |
| `World` | Holds the terrain and the vehicles and moves time forward. Keeps the vehicles above the ground and on the map. Knows neither their physics nor their commands. |
| `Vehicle` | Interface for everything that moves. Each vehicle contains its own state, physics and command. |
| `ControlInput` | Flight input from -1 to 1, the same for every device and vehicle. Each vehicle turns it into its own command. |
| `KinematicPoint` | The only vehicle for now, a stand-in for the drone. It has no mass and flies exactly at the requested velocity. |
| `geometry` | `Position`, `Orientation` and both together as `Transform`. Used by everything that has a place in the world. |
| `Terrain` | Ground as an immutable grid of heights. Answers "how high is the ground here?" and "is this point on the map?". |
| `TerrainGenerator` | Interface for creating a `Terrain`. Each source of terrain is a separate class. |
| `logging_setup` | Console and file logging, configured once by the entry point. |

## Time

`World.step()` moves the simulation forward by one fixed time step (0.01 s by
default), independent of the frame rate. Whoever runs the simulation decides when to call
it: the viewer keeps up with real time, training can run as fast as possible.

An agent decides less often than the simulation moves. `World.step(count)` runs many steps
with the same command, so the time between two decisions is always a multiple of the time
step.

## Principles

1. **Dependencies point towards the simulation.** Nothing outside `viewer` may import
   `viewer`, and only `viewer` may use raylib. CI checks both rules; run
   `uv run lint-imports` to check them locally.
2. **Parts are passed in, not created inside.** The entry point builds the objects and
   hands them over through constructors, so each can be replaced or tested alone.
3. **Interfaces only where there are variants.** Terrain sources and vehicles have
   one; other classes stay concrete until a second variant is needed.
4. **Data is separate from how it is made and shown.** `Terrain` knows neither its
   generator nor its mesh.
5. **Physics belongs to the vehicle, the environment to the world.** Mass, thrust and
   limits are part of a vehicle. Terrain, time and later wind are shared by all of them.
6. **A person and an agent steer in the same way.** Both use `ControlInput` or the command
   of the vehicle, so recorded flights of a person can be used for learning.
7. **One set of units and axes** (ADR-0001). SI units and radians. Field names show which axes a
   value uses:
   - `x`, `y`, `z`: axes of the world, pointing east, north and up (ENU);
   - `forward`, `left`, `up`: axes of the vehicle, which turn together with it (FLU).

   `Orientation` links the two. Data in other axes, such as those of a graphics library or
   an autopilot, is converted where it enters or leaves the program.
8. **Results are repeatable** (ADR-0002). The time step is fixed, so the same commands always give the
   same run. Future random elements must use a seed.

## Extending

- **New terrain source:** add a `TerrainGenerator` in `terrain/generators/`.
- **New vehicle or physics model:** add a folder in `vehicles/` with the `Vehicle` and
  its command. `World` does not change.
