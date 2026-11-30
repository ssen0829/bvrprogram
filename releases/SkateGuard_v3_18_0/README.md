# CR8.4 recovery candidate / SkateGuard 3.18.0

Direct parent: actual CR8.4 /3.9.1 /Player172.
Only tactical difference: pressure.POLICY opening 35 ->0 seconds.
The second aircraft no longer spends the first35s on outward OFFSET_APPROACH.
Normal independent approach and nearest-cover allocation apply immediately.
58/48km shot envelope,35s missile support,60km/60s defense,
pending coverage reservations and passive-response learning retain CR8.4 behavior.

Same-condition local comparison: original 12W/10D/2L;
candidate 12W/12D/0L. Seeds uncontrolled.
Synthetic opponents are NOT actual leaderboard implementations.
No measured platform ELO and no guarantee of defeating actual v6.
Entry: player.py; standard library only.
Evidence: reports/CR84_RECOVERY_REVIEW.md in repository.
