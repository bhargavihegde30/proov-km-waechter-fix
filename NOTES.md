# What I checked, and what the agent got wrong

## What the agent got wrong
The agent did not get the core fixes wrong, but I had to watch it on judgment calls it made without asking:

- **Missing readings in the average.** The brief only said the report must not crash. The agent chose to leave cars with no `last_service_km` out of the average wear, instead of counting them as 0%. Counting them as 0% would quietly pull the average down, so I accepted the exclusion, but it was a decision the agent made on its own.
- **Dead code deleted without a per-item sign-off.** After listing the helper-file problems, the agent went on to delete `mean`, `is_due`, `parse_service_date`, `chunk_list`, `get_setting` and `debug` in one go. I checked by searching the repo that nothing still called them. `get_int` had to stay because `verify.py` imports it, and `km_to_miles` is marked "do not touch" in the code, so it was kept and fixed instead of deleted.
- **The "do not touch" comment on the miles helper.** `km_to_miles` carries a comment saying not to touch it, yet `MILES_PER_KM = 1.609` is the miles-to-km factor, so every UK figure was about 2.6 times too large. That bug was in a file with no test, so only reading the constant, or running `verify.py` (100 km gave 160.9 miles), shows it.
- **A warning instead of an error for unknown settings keys.** The agent made unknown keys in `settings.cfg` print a warning. It does not fail the run, so a typo can still scroll past. That is a choice, not the only right answer.

## What I checked before I accepted its work
- I checked `pytest` before any change (3 failed) and after the fixes (4 passed, including the new missing-reading test).
- I checked `python verify.py` before and after. It started at 2 of 11 and ended at all PASS once the analysis and these notes were done.
- The 15000 km interval and the 80 percent threshold are unchanged: `verify.py` checks both the constants in `km_wachter.py` and the values read from `settings.cfg`, and `settings.cfg` was never edited.
- 14,900 of 15,000 km now reads 99.3% and is flagged. A car with no reading is not flagged.
- I checked the nightly report on `fleet_sample.json` and saw the output. The 109% average comes from VOS-1902: 31,200 km on the odometer with a last service at 0 km, so it is genuinely over 200% worn.

## What the data actually said
In `fleet_history.csv` (120 cars, 26 broke down), total mileage and age do not separate the groups at all. Both groups average about 53,000 km and about 5.9 years, and the correlations with breakdown are 0.00 and -0.00. The factors that do separate them are `km_since_service` (correlation 0.40), `avg_daily_km` (0.25) and `load_factor` (0.22). So cars that are overdue for a service, driven hard and heavily loaded break down, not "old, high-mileage" cars. The risk score in `analyze.py` uses only those three. It gives cars that broke down an average of 71.5 out of 100 against 45.0 for the others, which is a sanity check on the same data it was built from, not a test on new cars.
