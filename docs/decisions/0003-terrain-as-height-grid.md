# ADR-0003. Terrain as a grid of heights

- **Date:** 2026-12-28
- **Issue:** #17
- **Source:** supervisors' brief (elevation data as a matrix)

## Context

We need the ground height at any point, for collisions now and for line of sight later.

## Decision

Terrain is a regular grid of heights, centred on the world origin. Between the nodes we use
bilinear interpolation: a weighted average of the four nearest nodes. It is simple, fast and
never goes above or below those nodes.

Asking for a point off the map is an error, because a guessed height would hide mistakes.

## Consequences

- One height per point, so no caves, bridges or overhangs.
- Details smaller than the grid spacing are lost.
- The slope changes suddenly at cell edges. Look at this again if something needs a smooth
  slope, such as trajectory optimisation close to the ground.
