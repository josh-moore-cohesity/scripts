# Cassandra Protection Group Excluded Objects Report

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`cassandra_excludes_report.py` reports the keyspaces and tables that are excluded from Cassandra protection groups. For each cluster it connects through Helios (or MCM) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, reads the protection jobs from the `/backupjobs` API, keeps the Cassandra jobs (job type 38), and writes one CSV row per exclusion, along with the protection group's source name, primary host and selected data center.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `cassandra_excludes_report.py`

## Components

* `cassandra_excludes_report.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Report on one or more clusters

Report on a single cluster:

```
python cassandra_excludes_report.py -v helios.cohesity.com -i -c mycluster1
```

Report on several clusters:

```
python cassandra_excludes_report.py -v helios.cohesity.com -i -c mycluster1 mycluster2
```

Read the cluster names from a text file (one per line):

```
python cassandra_excludes_report.py -v helios.cohesity.com -i -cl clusterlist.txt
```

### Output

The report is written to `cassanda_pg_excludes-<date>.csv` (the spelling "cassanda" is how the script names the file) in the current directory, with the following columns:

| Column | Description |
| --- | --- |
| Cluster | Cluster name |
| PG Name | Protection group name |
| Custom Source Name | Custom name of the protection group's registered Cassandra source |
| Primary Host | Primary host of the Cassandra cluster (from the registered source) |
| Selected DC | The first selected data center of the protection group, or `All` if none is selected |
| Exclude Type | `Keyspace` or `Table` |
| Exclude Name | Name of the excluded keyspace or table |

A protection group with no exclusion information at all is listed once with `NA` in the Exclude Type and Exclude Name columns. Rows are sorted within each protection group.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -p, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code (accepted, but not passed to authentication by this script) |
| -e, --emailmfacode | Send the MFA code by email (accepted, but not passed to authentication by this script) |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names to report on (space separated). Either -c or -cl is required |
| -cl, --clusters | Text file of cluster names, one per line. Either -c or -cl is required |

## Notes

* At least one cluster must be given with `-c` or `-cl`. The script exits with `no clusters specified` otherwise.
* The cluster is selected with `heliosCluster()` only when `-mcm` is used or the vip is `helios.cohesity.com`. If you connect directly to a cluster, the cluster names given are not used to switch clusters, so list only that one cluster.
* The `-m` and `-e` MFA parameters are defined but are not passed to the authentication call in this script, so MFA is not applied through them.
* Only the first entity of each exclusion entry is read, and only exclusion types 1 (Keyspace) and 2 (Table) are named. The script does not handle other exclusion types.
* A protection group that has an `excludeSources` list that is present but empty produces no row, whereas a group with no `excludeSources` field at all is listed with `NA`.
* Paused protection groups are included in the report.
* The output file is created in the current directory and overwritten if it already exists for the same date.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/Excluded%20Objects/cassandra_excludes_report.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
