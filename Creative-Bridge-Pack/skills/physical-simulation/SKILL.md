---
name: physical-simulation
description: Design locomotion, physics experiments, particle systems, and Houdini/MuJoCo test pipelines for the current game repository.
---
Keep one authoritative runtime physics system. Separate animation intent, joint control, contacts, visual particles, and physical fluid simulation. Use the bounded Houdini geometry and MuJoCo pendulum tests only as connectivity demonstrations. For richer models, author schema-checked scene data or reviewed code; request an operator-run application test. Set cost bounds, test deterministic inputs, list units and validate output hashes. Do not imply the companion trains controllers or performs cinematic simulation.
