# Provenance

Parent: releases/SkateGuard_v3_9_1, actual published CR8.4.
focus.py changes FIRST 58000 -> 62000, FOLLOW 48000 -> 54000 and prioritizes
nearest eligible target before coverage, following published CR8.1 / 3.6.0.
revision.py comes from 3.11.0; __init__.py exports its AdaptiveFlight.
All other Python behavior is unchanged from CR8.4 except package namespace.

Evaluated source: experiments/merge8184/nearest8184. Release Python sources
differ only by the unique local package name merge315_core.
Original archives and original sources remain unchanged.
