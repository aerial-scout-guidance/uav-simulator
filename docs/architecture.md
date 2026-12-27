# Architecture

High-level design of the simulator: its main parts, how they depend on each other and
the rules that keep them apart. Details live in the docstrings.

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
        drone["Drone<br/>state and dynamics"]
        generators["TerrainGenerator<br/>Gaussian hill, procedural*, external data*"]
        terrain["Terrain<br/>height grid"]
    end

    world --> terrain
    world -.-> drone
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
    class world,terrain,generators,l1 ready
    class viewer,l2 wip
    class drone,learning,l3 planned
```

Arrows point from the part that uses another to the part being used. Classes marked
with \* exist but raise `NotImplementedError`.

The viewer is a quick proof of concept, made only to have some preview of the simulation.
It will be properly designed and implemented later, so it is not described here.

## Components

| Component | Responsibility |
| --- | --- |
| `World` | Holds the state of the simulation. For now it is only the terrain. |
| `Terrain` | Ground as an immutable grid of heights. Answers "how high is the ground here?" and "is this point on the map?". |
| `TerrainGenerator` | Interface for creating a `Terrain`. Each source of terrain is a separate class. |
| `logging_setup` | Console and file logging, configured once by the entry point. |

## Time

The world does not change over time yet. Once the drone is added, the simulation will
advance in fixed time steps, independent of the frame rate.

## Principles

1. **Dependencies point towards the simulation.** Nothing outside `viewer` may import
   `viewer`, and only `viewer` may use raylib. CI checks both rules; run
   `uv run lint-imports` to check them locally.
2. **Parts are passed in, not created inside.** The entry point builds the objects and
   hands them over through constructors, so each can be replaced or tested alone.
3. **Interfaces only where there are variants.** Terrain sources have one;
   other classes stay concrete until a second variant is needed.
4. **Data is separate from how it is made and shown.** `Terrain` knows neither its
   generator nor its mesh.
5. **One set of units and axes.** SI units and radians; x points east, y north and z up.
   Code that needs other axes, such as a graphics library, converts at its own boundary.
6. **Results are repeatable.** This applies from the first moving or random element: a
   fixed time step and seeded randomness, so the same seed and actions always give the
   same run.

## Extending

- **New terrain source:** add a `TerrainGenerator` in `terrain/generators/`.
- **New object in the world:** add its state and behaviour to the simulation, without any
  drawing code.
