# Cassandra Recoveries - Report and Restore

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

This folder contains two scripts for Cassandra recoveries on Cohesity clusters, both built on the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper and the v2 `data-protect` APIs:

* `cassandra_recoveries.py` reports on recent Cassandra recovery tasks across one or more clusters (status, run time, percent complete, estimated time remaining and the latest "map" progress message) and writes the results to a CSV file.
* `restoreCassandra_custom_name.py` starts a recovery of a Cassandra keyspace or table from a protected source, optionally renaming it, restoring it to another Cassandra source, applying a suffix, overwriting, limiting it to certain data centers, and waiting for the task to finish.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as the scripts
* A Helios (or MCM) connection (required for the report script; the restore script can also connect directly to a cluster)

## Components

* `cassandra_recoveries.py` - recovery report script
* `restoreCassandra_custom_name.py` - recovery (restore) script
* `pyhesity.py` - the Cohesity REST API helper module

## Recovery Report (cassandra_recoveries.py)

### Single Cluster, Last 7 Days

The default time range is the last 7 days:

```
python cassandra_recoveries.py -i -c clusterA
```

### Multiple Clusters, Custom Time Range

```
python cassandra_recoveries.py -i -c clusterA clusterB -days 15
```

### Clusters From a List File

One cluster name per line:

```
python cassandra_recoveries.py -i -cl clusters.txt -days 10
```

### Filter by Status

Only recoveries that are currently running, over the last 10 days:

```
python cassandra_recoveries.py -i -c clusterA -days 10 -s running
```

Output is written to `recovery_details-<date>.csv` (date as `YYYY-MM-DD`) in the current directory, with the columns `Cluster, Task Name, Start Time, End Time, Run Time, Status, % Complete, Estimated Time Remaining, Map %, Warnings, Messages`. The estimated time remaining is in hours. For a recovery that has not ended, `End Time` is blank and `Run Time` is the time since it started.

### Report Parameters

#### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code (accepted but not used by this script, see Notes) |
| -e, --emailmfacode | Send the MFA code by email (accepted but not used by this script, see Notes) |

#### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names (space separated). Required unless -cl is used |
| -cl, --clusters | Text file of cluster names (one per line). Required unless -c is used |

#### Filters

| Flag | Description |
| --- | --- |
| -days, --daysback | Number of days back to look for recoveries (default is 7) |
| -s, --status | Only show recoveries with this status: all, succeeded, failed, running or canceled (default is all) |

## Recover a Keyspace or Table (restoreCassandra_custom_name.py)

### Restore the Latest Backup

Recover the most recent backup of a keyspace or table back to its source:

```
python restoreCassandra_custom_name.py -i -c clusterA -s cassandra-source -n mykeyspace
```

### Restore Under a New Name and Wait

Recover with a new name and wait for the task to finish:

```
python restoreCassandra_custom_name.py -i -c clusterA -s cassandra-source -n mykeyspace -r mykeyspace_restored -w
```

### Restore to a Different Cassandra Source

```
python restoreCassandra_custom_name.py -i -c clusterA -s cassandra-source -n mykeyspace -t other-cassandra-source
```

### Restore With a Suffix, Overwrite and Data Centers

```
python restoreCassandra_custom_name.py -i -c clusterA -s cassandra-source -n mykeyspace -x _restored -o -dc dc1 -dc dc2
```

### Restore From a Point in Time

Use the latest snapshot at or before a date and time (`YYYY-MM-DD HH:MM:SS`). See the Notes before using this option:

```
python restoreCassandra_custom_name.py -i -c clusterA -s cassandra-source -n mykeyspace -dt "2026-12-01 14:30:00"
```

### Restore Parameters

#### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |
| -org, --tenant | Organization (tenant) to impersonate (default is none) |
| -c, --clustername | Name of the cluster to connect to (required when connecting to Helios or MCM; a single cluster) |

#### What to Recover

| Flag | Description |
| --- | --- |
| -s, --sourcename | Name (or custom name) of the registered Cassandra source to recover from. Required |
| -n, --objectname | Name of the keyspace or table to recover. Required |
| -dt, --recoverdate | Recover the latest snapshot at or before this date and time, format `YYYY-MM-DD HH:MM:SS` (default is the latest snapshot) |

#### Recovery Options

| Flag | Description |
| --- | --- |
| -r, --newname | Rename the recovered object to this name |
| -t, --targetserver | Name (or custom name) of another registered Cassandra source to recover to (default is the original source) |
| -x, --suffix | Suffix to apply to the recovered object |
| -o, --overwrite | Overwrite the existing object (default is no overwrite) |
| -dc, --datacenter | Data center to recover. Repeat the flag for more than one |
| -cc, --concurrency | Concurrency for the recovery (default is not set, which lets the cluster decide) |
| -bw, --bandwidth | Bandwidth limit in MBps (accepted but not used by this script, see Notes) |
| -w, --wait | Wait for the recovery to finish, checking every 30 seconds |

## Notes

* `-m` and `-e` are accepted by `cassandra_recoveries.py` but are not passed to its authentication call, so MFA codes are not sent. Use an API key (`-i`) instead. `restoreCassandra_custom_name.py` does pass them.
* `cassandra_recoveries.py` takes the most recent progress event containing the text "map" from each recovery's progress monitor for the `Map %` column. A recovery that has no such event can stop the script with an error (or show a stale value from the previous recovery).
* In `cassandra_recoveries.py`, commas in `Messages` and in the map progress text are replaced (with `-` and `;`) so the CSV stays aligned. `Warnings` is written as returned.
* The `-s` filter in `cassandra_recoveries.py` is a partial match against the recovery status, and `all` (or omitting it) shows every status.
* `restoreCassandra_custom_name.py` matches the source by name or custom name, and the object by exact (case-insensitive) keyspace or table name from the indexed-object search. It creates a recovery task named `Recover_Cassandra_<source>_<date>_<time>`.
* In `restoreCassandra_custom_name.py` the snapshot to recover is only added to the recovery request when `-dt` is not used (the latest snapshot is chosen). When `-dt` is used the script selects a snapshot but does not add it to the request, so a point in time recovery with `-dt` may not work as intended. Verify the result, or recover the latest snapshot, until this is confirmed.
* `-bw` is accepted but the recovery request always sends `bandwidthMBPS` as null, so the bandwidth limit is not applied.
* With `-w`, the script returns exit code 1 even when the recovery succeeds, because the success check in the script is misspelled. Do not rely on the exit code to detect success; read the printed `Restore task finished with status` line.
* `cassandra_recoveries.py` always selects clusters through Helios and is intended to be run against Helios or MCM. `restoreCassandra_custom_name.py` only selects a cluster when connected to Helios or MCM.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/Recoveries/cassandra_recoveries.py
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/Recoveries/restoreCassandra_custom_name.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
