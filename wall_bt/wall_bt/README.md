# Wall benchmark actor

Action-interface 2.0.0 port of the `wall` behaviour tree from the `bvr_env` repository
(`bvr_actor/actor_libs/wall_bt`). The tree structure, node names, thresholds (`WallConfig`) and planner
logic are unchanged. Only the plumbing changed so the package meets the submission rules (standard library
only, plain `Player` with `reset` / `step`):

| Upstream | Here |
|----------|------|
| `py_trees` composites and blackboard | memory-less `Sequence` / `Selector` and one plain blackboard per jet (`wall_core/tree.py`) |
| `StructureObsWrapper` dataclasses | the runner's raw mission frame `obs["raw"]`, read as dicts (`wall_core/picture.py`) |
| `bvr_env` geometry, enums, `Config`, preset offsets | vendored in `wall_core/geo.py` |
| kills from `WpnEvaluateWrapper` metrics + `hits` | kills from `raw["hits"]` (the metrics come from the same events) |
| `WallFlight.shared` module registry | one `WallFlight` per `Player`, rebuilt on every `reset` |
| `target_select` = index in the mission's targets dict | index in the runner's range-sorted `obs["targets"]`; the runner maps it back |

The actor reads only its own side's platforms, its own missiles and its own jets' target tables. It never
reads the enemy side of the raw frame. When an observation has no `raw` frame (for example the upload
check's fake observation), every live jet gets `CLIMB_POSITION`.

## Doctrine

The two jets fly line abreast 5–10 km apart and commit on one shared BVR timeline. They split targets by
azimuth, or both take the lead bandit when the bandits are in trail. Both fire one volley on the lead's
call and leave together. Before each commit the lead picks Skate (shoot at 48 km, crank in support, leave at
the 36 km DOR or once the missiles go pitbull) or, when outnumbering the bandits, Banzai (shoot at 38 km, notch
outward for 15 s, then press or leave). Print the tree with `python player.py`.

## Run it locally

With an AFSIM mission container publishing its gRPC port (for example `bvr-wall` on host port 19962):

```powershell
python backend/scripts/smoke_local_runner.py --port 19962 --steps 900 --timeout 1200 `
    --red backend/players/examples/wall_bt/player.py --blue backend/players/builtin/grind/player.py
```

Package it for upload from this directory:

```bash
zip -r ../wall_bt.zip . -x '*.pyc' -x '__pycache__/*'
```
