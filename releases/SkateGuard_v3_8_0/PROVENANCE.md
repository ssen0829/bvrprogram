# Provenance

Derived from the supplied Wall behavior tree and prior SkateGuard 3.7 (CR8.2).
The new pressure module adds pending-request accounting, an isolated opening
role and reference-preserving defensive weapons. No opponent fighter truth,
platform identity or opponent source code is used at runtime.

Platform evidence: incoming/cr82_review (68 records, 54 independent trajectories)
and incoming/cr81_review (54 records). Logs missing or limited to backend startup
are recorded as insufficient evidence, never treated as Player decision logs.

The tested high83 snapshot is equivalent to this release's Python source after
renaming high83_core to pressure38_core. See scripts/audit_cr83.py.
