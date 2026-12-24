# H-RES-149 — The Session's Cache Is Built That Morning

- **Status:** Research's ruling of 2026-12-24 on H-RES-149. It replaces the timing in `h_res_145_evening_cache_ruling_2026-12-23.md` (`87ad0ace…`) §1: the evening build of conditions 1 and 4, and the 22:00 ET deadline of condition 3. That file is not edited. Zero markers.
- **Reason, as relayed:** Yahoo's 2026-12-23 bar was not complete for all symbols until 01:52 ET the next day. An evening build would often have found it missing.

## 1. The timing

For 2026-12-28 to 12-31 and for Phase B, on each session day (ET):

| Time | Step |
|---|---|
| 06:15 and 07:00 | Scheduled build and commit |
| 08:04 | Check that a valid cache for the session is on main |
| By 09:00 | Manual build on main, if the check found none |
| First tick | The pipeline builds the cache itself, if none is on main |

The rest of H-RES-145 §1 stands: the same code, validity check and 0.1% guard, and no scheduled fill of a newly missing session.

## 2. Three conditions

1. **A late job writes nothing.** The scheduled build exits without writing if a valid cache for the session is already on main, or if it is 09:00 ET or later. GitHub's schedules have fired hours late, and a cache committed after the first tick could change the day's frame between ticks. The manual build has the same 09:00 limit.
2. **The times are Eastern all year.** GitHub's schedules are in UTC, so the job allows for the clock change of 2027-03-14 and the one in November.
3. **The 08:04 check does not depend on GitHub's schedule.** It uses the external trigger. Otherwise one fault could stop both the build and the check.

## 3. A newly missing session

- **2026-12-28 to 12-31:** the manual step by 09:00 is required. A person retries the vendor and, if the session is still missing, fills it. A failure left to the first tick could be a second fallback session.
- **From 2027-01-04:** the manual step is optional. The first-tick build retries the vendor and fills, as `h_res_144_daily_fill_build_ruling_2026-12-23.md` §1 allows, so no session depends on a person being available.

The unlanded §5 row of 2026-12-24 needs no change. It fills a session the vendor "has not supplied by the first tick", and a fill made by 09:00 follows a retry that morning.
