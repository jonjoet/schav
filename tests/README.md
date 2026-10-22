# Milestone 1 bounded checks

Phase A provides container-only standard-library unit checks plus a metadata-only
Nextflow v2 helper batch. No scientific end-to-end or browser run belongs to this
checkpoint. The one integrated fixture run and one browser pass remain task 7.

```bash
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp/schav-m1-checks"
tests/unit.sh
# An optional filename pattern limits reruns to affected unit scripts:
tests/unit.sh 'test_donor_reference.py'
tests/lib/nextflow_docker.sh --metadata-batch
```

The unit container has 2 CPUs/2 GiB, read-only source, no network and UID/GID-owned
scratch under its evidence directory. It also generates the tiny shared fixture
family and `expected.json`. Every case and log remains inspectable.

The metadata batch has no Docker socket and schedules no tasks. It checks typed
resource/Boolean/numeric/unknown-option decisions, quoted/BOM table discovery,
synchronous report copying before success/invalid/unavailable-only decisions,
copy failure, compilation/preview, and an unset-parser config check. It retains
the pinned 26.04.6 distribution checksum and effective config. This bounded batch
does not claim the complete upstream resource-vector suite.

The reused launcher accepts ordinary Nextflow argv too; task mode is reserved for
the task-7 capstone (`SCHAV_NXF_DOCKER_MODE=tasks`) and uses the existing Docker
socket group without changing host groups. Preserve explicit `--max_cpus 4
--max_memory '4 GB'` and a run-local executor cap of 4 CPUs/4 GiB for that run.
`RUN.txt`, source snapshot/checksum and contract/fixture hashes start each fresh
run directory. Never reuse a result from another commit or dirty snapshot.
