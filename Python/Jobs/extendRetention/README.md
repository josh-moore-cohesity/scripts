# Extend Retention of Weekly, Monthly and Yearly Backups

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`extendRetention.py` extends the retention (expiry) of existing backup runs for the protection groups you select, so that a weekly, monthly or yearly backup is kept longer than the policy's normal retention. For each selected group it looks at the group's restorable runs, picks the runs that started on a chosen day of the week, day of the month or day of the year, and, if the retention you ask for would expire later than the run's current expiry, updates the run so that it expires `<retention days>` after the run started. The script connects through Helios (or directly to a cluster) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, selects groups through the `protectionJobs` API and extends runs with a `PUT` to `protectionRuns`. Retention is only ever extended, never shortened.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `extendRetention.py`

## Components

* `extendRetention.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

Keep Sunday backups for 35 days and the backups from the 1st of each month for 365 days, for every protection group whose name starts with `PROD` or contains `DEV`:

```
python extendRetention.py -v helios.cohesity.com -i -c mycluster -j 'PROD*' -j '*DEV*' -wr 35 -w 6 -mr 365 -m 1
```

Keep the backups from January 1 for 7 years, and the backups from the 1st of each month for one year, also extending replicated copies:

```
python extendRetention.py -v helios.cohesity.com -i -c mycluster -j 'PROD*' -yr 2555 -y 1 -mr 365 -m 1 -r
```

Connect directly to a cluster:

```
python extendRetention.py -v mycluster.mydomain.com -u myuser -d mydomain.net -j 'PROD*' -wr 35
```

When a run matches more than one of the schedules, the first match wins in the order yearly, then monthly, then weekly, and only that retention is applied.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mfa, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |
| -mcm, --mcm | Connect through MCM |
| -c, --clustername | Cluster to connect to. Required when connecting to Helios or MCM |

### Protection Group Selection

| Flag | Description |
| --- | --- |
| -j, --jobfilters | Protection group name or wildcard pattern (repeat the flag for more than one). Required. Matching is case-insensitive and uses shell style wildcards such as `PROD*` or `*DEV*`; quote patterns so your shell does not expand them |

### Retention Schedule

At least one retention flag (`-wr`, `-mr` or `-yr`) is needed for the script to do anything.

| Flag | Description |
| --- | --- |
| -wr, --weeklyretention | Days to retain the weekly backups, counted from the run start time |
| -w, --dayofweek | Day of the week that defines the weekly backup, 0 = Monday through 6 = Sunday (default is 6, Sunday) |
| -mr, --monthlyretention | Days to retain the monthly backups, counted from the run start time |
| -m, --dayofmonth | Day of the month that defines the monthly backup (default is 1) |
| -yr, --yearlyretention | Days to retain the yearly backups, counted from the run start time |
| -y, --dayofyear | Day of the year that defines the yearly backup, 1 to 366 (default is 1, January 1) |
| -r, --includereplicas | Also extend the retention of replicated (remote) copies of each run |
| -o, --offset | Hour offset used when deciding which day a run started on (default is -8). The run start time is shifted by `offset + 8` hours before the day tests are made, so the default applies no shift |

### Email Settings (not used)

| Flag | Description |
| --- | --- |
| -ms, --mailserver | Accepted, but no email is sent by this script |
| -mp, --mailport | Accepted, but no email is sent by this script (default is 25) |
| -to, --sendto | Accepted, but no email is sent by this script |
| -fr, --sendfrom | Accepted, but no email is sent by this script |

## Output

The script prints each affected group and each run it extends, for example `2026-11-29 20:00:01 extending retention to 2027-01-03 20:00:01`, or `No actions taken`. The same information is appended to `extendRetentionLog.txt` in the current directory, with a header for each run of the script and the list of selected groups.

## Notes

* The script makes changes immediately. There is no preview mode, so test with a narrow `-j` filter first.
* Only restorable runs of type regular or full whose snapshots have not been deleted and whose local copy has finished are considered, and only the most recent 1000 runs of each group are examined.
* A run is only changed if the new expiry (run start plus the retention days) is later than its current expiry, so running the script repeatedly is safe.
* Every run that started on the matching day is extended, not just the first one of that day.
* The day of week, day of month and day of year tests use the run start time as converted to the local time of the machine running the script, adjusted by `-o`. If runs near midnight are being picked on the wrong day, adjust `-o`.
* If no group matches the filters, the script prints `No Jobs Match Search Criteria` and exits with an error.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/extendRetention/extendRetention.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
