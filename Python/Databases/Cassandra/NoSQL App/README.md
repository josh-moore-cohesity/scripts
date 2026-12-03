# Cohesity NoSQL App Status Report

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`nosql_app_status.py` reports the install state, running state, version, uptime and health of the "NoSQL and Hadoop Service" marketplace app (used for Cassandra and other NoSQL protection) on one or more Cohesity clusters. It connects through Helios (or MCM) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper. For each cluster it reads `cluster/appSettings`, and when apps are enabled in bare metal mode it reads `apps` and `appInstances` and writes the results to a CSV file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `nosql_app_status.py`
* A Helios (or MCM) connection, because each cluster is selected with `heliosCluster()`

## Components

* `nosql_app_status.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### All clusters connected to Helios

If no cluster is specified, the script queries every cluster that is connected to Helios:

```
python nosql_app_status.py -v helios.cohesity.com -i
```

### Specific clusters

```
python nosql_app_status.py -v helios.cohesity.com -i -c mycluster1 mycluster2
```

Read the cluster names from a text file (one per line):

```
python nosql_app_status.py -v helios.cohesity.com -i -cl clusterlist.txt
```

### Output

The report is written to the current directory as `nosql-app-status-<date>.csv`. When `-cl` is used, the name of the cluster list file (without its extension) is included: `nosql-app-status-<listname>-<date>.csv`. The columns are:

| Column | Description |
| --- | --- |
| Cluster | Cluster name |
| App Name | `NoSQL and Hadoop Service` |
| Version | App version (the instance's `devVersion`) |
| Installed | Install state of the app on the cluster (`Not Installed` if the app is not found) |
| State | Instance state (instances in the `kTerminated` state are ignored) |
| Duration | How long the instance has been running, formatted as `N days: N hours: N minutes` |
| Health Status | Instance health status (for example `kHealthy`) |
| Health Detail | Instance health detail text |

The script also prints to the screen the app name, health status and health detail for any instance that is not `kHealthy`.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -i, --useApiKey | Use an API key for authentication |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names to check (space separated). Optional |
| -cl, --clusters | Text file of cluster names, one per line. Optional |

## Notes

* This script has no `-p` / `--password` or `-d` / `--domain` parameter. Authenticate with an API key (`-i`) or let the script prompt for the password.
* If neither `-c` nor `-cl` is used, the cluster list is taken from Helios (`cluster-mgmt/info`) and only clusters that are connected to Helios are checked. This requires a Helios connection.
* Only clusters whose app mode is bare metal (`kBareMetal`) are checked for the NoSQL app. A cluster with apps disabled gets a row containing only the cluster name and `Apps Disabled`. A cluster in any other app mode is skipped and produces no row.
* If the app is installed but no instance is running (excluding terminated instances), the row contains the cluster name, the app name, the install state and `Not Running` (four values only, so they land under the Cluster, App Name, Version and Installed headings: the install state appears under Version and `Not Running` under Installed).
* A cluster that cannot be queried is skipped with a message `API Error for <cluster> ...skipping`.
* The report rows are sorted alphabetically and the output file is overwritten if it already exists for the same date.
* The app is matched by the names `NoSQL and Hadoop Service` and `NoSQL & Hadoop Service`.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/NoSQL%20App/nosql_app_status.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
