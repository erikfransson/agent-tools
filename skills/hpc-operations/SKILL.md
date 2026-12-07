---
name: hpc-operations
description: Use when working on an HPC cluster - submitting or juggling Slurm jobs, inspecting compute or storage quotas, installing software or Python environments, organizing project directories, or cleaning up cluster storage.
---

Operating guidelines for working on HPC clusters.

## Login node

Keep the login node free for light shell work, file inspection, and job submission.
Submit even small tests as jobs on compute nodes rather than running compute or anything mildly heavy on the login node.

## Storage, quotas, and cleanup

Inspect disk usage and file counts with `storagequota` (or the cluster's equivalent command) before launching large batches or workflows that write many files.
Track both storage volume and file count (inodes), because hitting a hard quota limit on shared storage kills and disrupts running jobs for both you and colleagues.
Stay well below hard quota limits at all times.

Storage is tight, so clean up temporary files, test runs, and superseded outputs promptly, especially once local copies or compact results exist.
Work and delete carefully inside the current project's working directory so files belonging to other projects are never touched.
Ask for explicit confirmation with the path before deleting older runs, shared files, or anything outside the current project directory.

## Directory layout and naming

Keep `$HOME` mainly for software and light configuration, and place active projects and simulation runs outside `$HOME` on project or scratch storage.
Give each project one working directory on a cluster, or two to three across separate storage spaces when storage limits require it.
Use consistent project directory names across storage spaces and across clusters.
When a directory already exists for the current project, work inside it and place new simulation jobs in a clearly named subdirectory rather than creating a new top-level project directory.

## Software and environments

Place software builds under `$HOME/progs/` and Python environments under `$HOME/progs/envs/`.
When `$HOME` storage is tight, put the actual installation on project storage and symlink it into `$HOME/progs/` or `$HOME/progs/envs/`.
List every build and environment in `$HOME/progs/README.md`.
Check `$HOME/progs/README.md` and existing environments first, and try to reuse existing packages and environments instead of rebuilding what already exists.

## Jobs, projects, and queues

Inspect compute allocations and usage with `projinfo` (or the cluster's equivalent command).
All compute projects are open to use unless the user specifies otherwise.
Check project priorities with `sshare -U -l` or queued job priorities with `sprio -u $USER`, and move queued jobs between projects with `scontrol` depending on what is starting.

Prefix submitted job names with a short project code so jobs are recognizable in the queue, for example `NFM_` for `nep-foundational-model`.
Set walltimes tight so jobs start sooner, while keeping enough margin that runs do not get cut short before finishing.
Treat scheduler start-time estimates as rough guesses rather than reliable predictions.

Pack small jobs so allocations stay busy when practical, by combining tasks in one job, requesting only the cores needed, or packing small GPU runs with NVIDIA MPS (see the `mps-gpu-packing` skill).
Be aware that clusters may cancel jobs when GPU utilization or power draw stays below a policy threshold.
