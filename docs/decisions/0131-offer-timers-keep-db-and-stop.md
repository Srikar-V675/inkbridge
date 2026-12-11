# 0131 Offer timers keep their database and stop at shutdown

Status: accepted (INK-228), made while fixing the server test flake; the owner approved ticket work on this branch on 11 Dec 2026.

## Problem

The offer timers (the debounce scan and the quiet-window flush) read the database path when they fire, not when they are armed. A timer outlived the test that armed it, so a scan armed under one test's database opened the next test's database. That created an empty file with no schema, and the `fts_consistent` teardown failed with "no such table" (3 of 9 full server runs).

## Decision

- A timer carries the database path it was armed for. Its scan or flush uses that path, and a re-arm passes it on.
- The app lifespan calls `offers.stop()` on shutdown. It cancels pending timers and waits, up to 5 s, for running ones.

## Why

- A timer can then never write to a database other than the one that armed it.
- Test clients run the lifespan, so a test's timers stop with the test.
