# ADR-0002. Fixed time step of 0.01 s

- **Date:** 2026-12-28
- **Issue:** #7
- **Source:** our own choice, checked by measurement

## Context

The same commands must always give the same flight, on any computer and at any frame rate.
A shorter step is more accurate but slower.

## Decision

The world always moves in equal steps, 0.01 s by default. An agent decides every whole
number of steps: `World.step(count)` keeps the last command for `count` steps.

We flew a constant turn (15 m/s, 90°/s) for 10 s and compared it with the exact circle:

| Step | Largest error |
| --- | --- |
| 0.1 s | 1.50 m |
| 0.02 s | 0.30 m |
| **0.01 s** | **0.15 m** |
| 0.005 s | 0.08 m |

## Consequences

- The number of steps between decisions belongs to the learning setup and is not chosen
  yet.
- The measurement covers only `KinematicPoint`. Repeat it for the real drone model (#14),
  which may need a shorter step or a more accurate method.
