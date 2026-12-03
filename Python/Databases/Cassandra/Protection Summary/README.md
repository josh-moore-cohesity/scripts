# Cassandra Protection Summary Report

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`cassandra_protection_summary.py` produces a summary of Cassandra protection for one or more Cohesity clusters. For every Cassandra protection group (non-deleted) on each cluster it reports the primary host, custom source name, protected and unprotected table counts, the number of excluded keyspaces, whether the group is paused, and the storage consumed by the group. It uses the Cohesity REST API through the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) wrapper: the v2 `data-protect/protection-groups` API for the group list, `backupsources` for the protected/unprotected counts and `stats/consumers` for consumption. The results are written to a CSV file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `cassandra_protection_summary.py`
* Designed for use with Helios (or MCM), which is the default connection

## Components

* `cassandra_protection_summary.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Single Cluster

```
python cassandra_protection_summary.py -i -c clusterA
```

### Multiple Clusters

```
python cassandra_protection_summary.py -i -c clusterA clusterB
```

### Clusters From a List File

One cluster name per line:

```
python cassandra_protection_summary.py -i -cl clusterlist.txt
```

Output is written to `cassandra_protected_summary-<date>.csv` (date as `YYYY-MM-DD`) in the current directory, with the columns `Cluster, PG Name, Primary Host, Custom Name, Source Id, Protected Table Count, Unprotected Table Count, Excluded Keyspace Count, Paused, Consumption GB`.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -p, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code (accepted but not used by this script, see Notes) |
| -e, --emailmfacode | Send the MFA code by email (accepted but not used by this script, see Notes) |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names to report on (space separated). Required unless -cl is used |
| -cl, --clusters | Text file of cluster names (one per line). Required unless -c is used |

## Notes

* At least one cluster must be given with `-c` or `-cl`, otherwise the script prints `no clusters specified` and exits.
* The `Cluster` column is filled from the first name passed to `-c` for every row, not from the cluster being processed. When reporting on more than one cluster, the `Cluster` column will therefore show the first cluster for all rows (the other columns do come from the correct cluster). If you use only `-cl`, the script fails when it builds the first row.
* `-m` and `-e` are accepted on the command line but are not passed to the authentication call, so MFA codes are not sent. Use an API key (`-i`) instead.
* `Protected Table Count` and `Unprotected Table Count` come from the aggregated protected / unprotected entity counts of the group's Cassandra source. `Excluded Keyspace Count` is the number of excluded object IDs configured on the group. `Consumption GB` is the group's consumed storage in GB, rounded to 4 places. If a value cannot be read, the script writes `0` for it.
* Clusters with no Cassandra protection groups are skipped with a message. If a cluster cannot be selected in Helios, the script stops.
* The CSV file is created as soon as the script starts, so a file containing only the header row may be left behind if authentication fails.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/Protection%20Summary/cassandra_protection_summary.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
