---
name: mlip-training-active-learning-for-stability
description: Use when a machine-learned interatomic potential (NEP, MACE, any MLIP) breaks in MD and the next training generation should patch it, or when planning stability-driven structure generation for a new model generation. Triggers on "patch failure modes", "stability runs", "model breaks in MD", "pick failure structures for DFT", "active learning for stability", "diagnose a failure mode", "where is the PES wrong", "drag path", "fill the gap in the training set".
---

# MLIP active learning for stability

The goal is a next-generation model that no longer fails where the current one does.
The route: provoke every **failure mode** of the current models in MD, find the **onset** of each, and send DFT the frames right at that onset, so training learns the true energy there and the path to collapse closes.
Extra equilibrium data rarely does this, and a few dozen well-chosen onset frames often do.
When the frames themselves cannot reach the region the model gets wrong (section 5), construct the structures along the failure coordinate instead.

This skill describes the process.
The numbers in it are rough guides, and the right cell sizes, run lengths and counts depend on the system, the DFT cost and the compute at hand.

## Words used here

- **Failure mode**: one distinct way the structure goes wrong (a bond class breaking, a close contact, desorption, framework collapse, volume runaway), per molecule or motif and per model.
- **Onset**: the first frame where a failure starts. Note whether it persists or recovers, since a brief excursion is a weaker signal.
- **Pre-onset frame**: a frame shortly before or at the onset, with the structure still physical. These are the frames worth DFT.
- **Ledger**: the table of failure modes found so far, one row per event (run, model, motif, mode, T, time, failure or excursion).
- **Failure coordinate**: the one distance, angle or bond length along which a mode proceeds (a donor H onto a ring carbon, a proton between N and O, a molecule sinking onto a surface plane). Each mode has one; naming it is what makes a scan and a constructed path possible.
- **Hole**: a region of the failure coordinate where the model is flat or attractive while a reference model family or chemistry says it must rise. The hole, not the precursor, is what the frames must sample.
- **Drag path**: a series of structures made by moving one molecule rigidly, or one atom, along the failure coordinate from the normal contact into and past the hole.

## 1. Design the hunt

- **Every prototype**: start from all prototype structures in the project whose stability should be fixed.
- **Small cells suitable for DFT**: DFT is much cheaper for small cells, so smaller is better, and the selected frames then go straight to DFT. Some failure modes only appear in larger cells (collective events), and those need a few larger cells, with small windows cut around the event site afterwards.
- **Supercell diversity**: vary the supercell between seeds (for example 1x1x1, 1x2x1, 2x2x1, 3x2x1, 2x5x3), since cell shape and size change which failures appear.
- **Every model**: run every model variant at hand (tiers, seeds, hyperparameter variants). Each fails in its own places.
- **Many seeds**: many independent velocity seeds per model and prototype, weighted toward combinations that already fail in stability tests. A failure that is rare per molecule shows up once the seed count is high enough.
- **Heating ramps** as the main protocol: from a low temperature to well above the temperature the model will be used at. Each run puts its onset at one random temperature.
- **Holds** as the complement: a short undumped ramp to a temperature near a known onset, then a dumped hold there. Holds give many independent onsets near the temperature where a failure starts.
- **Dense dumps**: every 10 to 20 fs, so the last physical frame before an onset is on disk. Also dump one reference frame right after the initial minimisation.
- Start hybrid or molecular systems near 100 K, since a hot start with random velocities can tear the cell apart and fake a failure.

Fit the run length to the cluster's time and utilisation limits and to the disk space for full dumps, using a short benchmark of speed and dump size per frame.
How the runs are grouped into batches follows from storage and queue limits.

The step is done when the runs cover every prototype and model, with seeds weighted toward the known failures, and the first runs are confirmed stepping.

## 2. Find the onsets

Scan every frame of every run against the reference frame.
Look for, at least:

- **Close contacts**: the shortest distance per element pair below a floor (H-H, heavy-atom pairs, cation-cation, metal-metal), and fusion of neighbouring molecules.
- **Bond graph changes** among heavy atoms (cleavage, new bonds, group transfer), and completed H hops versus shared protons.
- **Detached atoms** and fragments, desorption of molecules from a surface.
- **Framework damage**: coordination loss, broken corner sharing, metal-metal pairs, ion loss.
- **Runaway**: volume or cell shape, temperature, energy.

[`onset_scan_example.py`](onset_scan_example.py) shows the core of such a scan: shortest distance per element pair, a volume band and a heavy-atom bond graph, reporting the first unphysical frame and the frames before it.
It is a starting point and inspiration for a project's own scanner, with example floors for a lead-iodide perovskite.
Calibrate the floors by plotting the per-pair curves of a few runs: too tight catches normal thermal motion, too loose hides a mode.

Scan strided first, then rescan densely around each candidate to place the onset exactly.
Check a few flagged events by eye.

The step is done when every run is scanned and every event sits in the ledger with its mode, model, T and time.

## 3. Keep the ledger and close the gaps

Summarise the ledger as a table of motif × mode × model, with the T range and the number of independent runs per mode.
Read it for **gaps**: modes seen in only one run, models never run on a motif, modes known from other tests (large-cell stability runs, earlier generations) but missing here.
Point further runs at the gaps: more seeds on thin modes, holds near their onset T, other models or cell sizes.

The hunt is done when every mode in the ledger has events from several independent runs, or is named as a gap with the reason it stays open.

## 4. Diagnose each mode and decide what the frames must contain

Onset frames show where a model goes wrong, not yet what is missing in the data.
Before selecting, diagnose each mode, one molecule or motif at a time, and let an independent reviewer re-derive the key numbers with fresh code.

1. **Read the onset by eye.** Load the frames around the onset one at a time and name the atoms, the pair types and the distances. Distinguish an unphysical contact (atoms of different molecules at a bond length, a molecule sitting in a distorted shape, a cap inside the slab) from chemistry. The precursor is often ordinary (a normal hydrogen bond, a detached molecule); the first unphysical step may complete inside one dump interval, so dense dumps matter here too.
2. **Compare with a model that survives.** Run the same metrics on the runs of a stabler model family or an earlier generation. If it reaches the same precursor and turns back, the gap is the energy beyond the precursor, not the path to it, and its frames cannot supply the missing region.
3. **Scan the failure coordinate.** Cut the failing pair or group from the frame with its environment, drag it rigidly along the coordinate, and evaluate every model at hand. A **hole** is where the failing model is flat or attractive while the reference rises by an electron-volt or more. Keep the scan geometries, they are the seeds of the drag paths.
4. **Check training-set coverage** on the same coordinate: histogram the matching pair distances in the training set with intra- and intermolecular pairs separated by each structure's own bond graph. The failure window is usually empty while the precursor window holds hundreds of structures.
5. **Use ensemble disagreement as a second detector.** The per-atom force spread across all available models, on pre-onset frames, random rattles and the candidate structures, flags held distorted states and unsampled environments. It is blind to failures that complete inside one dump interval, and a family with a systematic force offset inflates the cross-family spread, so rank by the within-family spread and read the cross-family difference against its baseline.
6. **Probe beyond the observed failures.** Drag every intermolecular pair type that can touch, stretch and compress every bond, move every H to each acceptor, push and pull the cap and the surface ions. Modes that the MD happened not to hit show up as holes here.

The step is done when every ledger mode has a named failure coordinate, a scan that shows the hole or shows agreement, a coverage count for its window, and a reviewer's verdict on the numbers.

## 5. Select and construct the structures

The frames worth DFT are the **precursor** (the frame before the onset, still physical), the **held distorted states** a model sits in, and the structures that span the hole.
Post-onset frames of a collapsing cell carry debris that crossed the vacuum and teach nothing.

- **Per mode**: roughly 5 to 15 frames or path points, drawn from several independent runs or sites, so the same mode is seen along slightly different paths. Within one event, take frames just before, at and just after the onset.
- **Per prototype**: aim for roughly 15 to 100 structures in total. A project with many molecules or motifs ends up with more overall.
- Spend the budget where the models fail most. A motif that never fails needs few or no failure frames.
- Pick for diversity within each mode: a fingerprint centred on the failing molecule or site, farthest point sampling, spread over models, cell sizes and temperatures.
- Take frames where the structure is still recognisable. A fully collapsed frame costs DFT time and teaches little, since the next model only needs to learn that the path there is uphill.
- **Construct drag paths where frames cannot reach the hole.** Cut a small window around the site (both faces capped so the cell stays neutral), rebuild distorted molecules from the frame before the onset, then move one molecule rigidly or one atom along the failure coordinate from the normal contact past the hole into the repulsive wall. Build dense (about 0.1 Å per point, finer around the hole), then keep per path the start, a point in the flat approach, the hole with a neighbour on each side, the inner end and any product state. Hand-built contacts in a relaxed prototype cell cover orientations the frames never visited. Vacuum dimers of neutral molecules are cheap and isolate the pair energy.
- **Stop a path on physical floors, not on the force screen alone.** A reference model untrained that deep lets a path run into absurd geometries; use floors on H to heavy-atom and heavy-atom pair distances, a bound on the energy rise, and 2.5x the bond length for stretches, and record which limit stopped each path.
- **Check every cut window against its source frame.** Windows cut from hot frames carry seam artefacts (ion pairs shorter than anywhere in the frame, duplicated ions in tilted cells); compare every pair type, across the inversion seam too, and repair the spectators with a short frozen-core relaxation when no shift passes.

Before anything goes to DFT, an **independent review** by a fresh subagent or fresh code, so the selector's assumptions are not reused, verifies each structure: composition and charge neutrality, intact framework where expected, no unphysical contacts beyond the mode itself, forces in a sane range, no duplicates, the coordinate recomputed from the coordinates against its label.
It also reads the selection against the ledger and the diagnosis: every mode represented from several runs or sites, the hole bracketed on every path, the spread over models, cells and temperatures as planned, and no motif taking most of the budget without a failure to justify it.
Expect the review to find something each round; one fix round per set is normal.

The step is done when every ledger mode has its frames or paths, or a stated reason for none, and every selected structure has passed the check.

## 6. Clean up

Keep the raw dumps until the selection is reviewed.
Then list them for deletion in one batch, keeping the run inputs, the reference frame, the logs and the event windows the selection came from.
If storage runs short earlier, list the dumps of runs with no event first, then of motifs that are already well covered.

## Delegation

The hunt splits into independent tasks: one MD batch, the scan of one batch, the diagnosis of one molecule or motif (step 4), the build of one molecule's paths, and the review of each.
Hand the MD and scan tasks to subagents with lower capability and effort than the main session (a smaller model at medium effort does most of them); give the diagnosis, the build and the reviews a capable model, since they read frames and judge chemistry.
Run them in parallel with a memory budget per agent (frames read one at a time, one force evaluation at a time), keep the ledger and the final selection in the main session, and pair every diagnosis and every structure set with its own independent reviewer.
