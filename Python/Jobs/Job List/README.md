# Protection Group Summary List

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`joblist.py` gives a high level summary of the active protection groups (jobs) on one or more Cohesity clusters: name, paused state, scheduled start time, environment and number of protected objects. The list can be filtered by environment, by name and by paused state, and can cover every cluster connected to Helios with `-c all`. It uses the v2 `data-protect/protection-groups` API through the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, prints each group to the screen and saves the same information to a CSV file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `joblist.py`
* A Helios (or MCM) connection (required for `-c all`)

## Components

* `joblist.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### All Clusters

List every protection group on every cluster connected to Helios:

```
python joblist.py -i -c all
```

### Filter by Environment

List all VMware groups on all clusters (the environment is the Cohesity environment name without the leading `k`, for example vmware, oracle, sql, physical):

```
python joblist.py -i -c all -e vmware
```

### Filter by Job Name

List VMware groups whose name contains "abc" (case-insensitive):

```
python joblist.py -i -c all -e vmware -j abc
```

### Paused Jobs Only

```
python joblist.py -i -c all -e vmware -paused
```

### Single Cluster

```
python joblist.py -i -c cluster1 -e oracle
```

### Multiple Clusters

Repeat `-c` for each cluster:

```
python joblist.py -i -c cluster1 -c cluster2 -e sql
```

### Clusters From a List File

One cluster name per line:

```
python joblist.py -i -cl clusters.txt -e sql
```

Output is written to `pg_summary-<date>.csv` (date as `YYYY-MM-DD`) in the current directory, with the columns `Cluster, Job Name, Paused, Start Time, Environment, Total Objects, AutoProtect Objects`.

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
| -mcm, --mcm | Connect through MCM |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | Cluster to report on. Repeat the flag for more than one cluster, or use `all` for every cluster connected to Helios. Required unless -cl is used |
| -cl, --clusters | Text file of cluster names (one per line). Required unless -c is used |

### Filters

| Flag | Description |
| --- | --- |
| -e, --environment | Only show groups of this environment, for example vmware, oracle or sql (case-insensitive). Optional, default is all environments |
| -j, --jobname | Only show groups whose name contains this text (case-insensitive, partial match). Optional |
| -paused, --paused | Only show paused groups. Optional |

## Notes

* Only active protection groups are listed (`isActive=True`, which excludes replica groups). The query asks the cluster not to use cached data.
* `Total Objects` is the group's `numProtectedObjects` value, or `NA` when the cluster does not return one.
* `AutoProtect Objects` is only filled in for VMware groups, and is the number of entries in the group's `vmwareParams.objects` list (the objects selected in the group, such as VMs, folders or tags). Rows for other environments have no value in that column and are one column shorter.
* `Start Time` is the hour and minute of the group's configured start time, shown as `HH:MM:SS`, or `NA` when the group has no start time.
* With `-c all` the script lists the clusters from Helios (`cluster-mgmt/info`). A cluster that is not connected to Helios is printed and written to the CSV as `<cluster>,Disconnected From Helios`. `-c all` therefore only works through Helios or MCM.
* `-c` and `-cl` are required even when connecting directly to a cluster. The names are only used to switch clusters in Helios or MCM.
* The script has no MFA options. Use an API key (`-i`) if the account requires MFA.
* If a cluster cannot be selected in Helios, the script stops.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/Job%20List/joblist.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
