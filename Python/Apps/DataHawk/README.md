# Report DataHawk App Health Status

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`datahawk_app_status.py` reports on the health of the DataHawk app (the apps named `DataHawk Engines` or `Advanced Data Security Engine`) on one or more Cohesity clusters. It connects to Helios, selects each cluster in turn, checks whether apps are enabled on the cluster (`cluster/appSettings`), looks up the app's install state (`apps`) and its running instances (`appInstances`), and writes the result to a CSV file. Any instance that is not healthy is also printed to the console. It uses the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `datahawk_app_status.py`
* A Helios connection (the script selects every cluster through Helios)

## Components

* `datahawk_app_status.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Report on All Clusters

With no cluster selection, every cluster that is connected to Helios is checked:

```
python datahawk_app_status.py -i
```

## Report on Specific Clusters

Give one or more cluster names:

```
python datahawk_app_status.py -i -c mycluster1
python datahawk_app_status.py -i -c mycluster1 mycluster2
```

Or use a text file of cluster names (one per line). `-c` and `-cl` can be combined:

```
python datahawk_app_status.py -i -cl clusters.txt
```

## Output

The report is written to the current directory:

* `datahawk-app-status-<date>.csv` (date is `YYYY-MM-DD`)
* `datahawk-app-status-<clusterlistname>-<date>.csv` when `-cl` is used, where `<clusterlistname>` is the cluster file name without its extension

Columns: `Cluster, App Name, Installed, State, Duration, Health Status, Health Detail`

| Column | Description |
| --- | --- |
| Cluster | Cluster name |
| App Name | `DataHawk Engines` or `Advanced Data Security Engine` |
| Installed | Install state of the app on the cluster (`Not Installed` if the app is not found) |
| State | State of the app instance |
| Duration | How long the instance has been running, formatted as `<days> days: <hours> hours: <minutes> minutes` |
| Health Status | Health status of the instance (`kHealthy` when healthy) |
| Health Detail | Health detail text of the instance |

Rows are sorted alphabetically. Special rows:

* `<cluster>,Apps Disabled` when marketplace apps are disabled on the cluster
* `<cluster>,DataHawk Engines,<install state>,Not Running` when no instance of the app is running (instances in the `kTerminated` state are ignored)

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -i, --useApiKey | Use an API key for authentication |
| -mcm, --mcm | Connect through MCM |
| -np, --noprompt | Do not prompt for a password |
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names to check, separated by spaces. Optional |
| -cl, --clusters | Text file of cluster names to check (one per line). Optional |

If neither `-c` nor `-cl` is used, all clusters that are connected to Helios are checked.

## Notes

* The script has no `-d` (domain) or `-pwd` (password) flags. With `-i` it uses the API key stored by pyhesity, or prompts for it.
* The app details are only collected for clusters whose marketplace apps mode is `kBareMetal`. A cluster in any mode other than `kBareMetal` or `kDisabled` gets no row in the report.
* A cluster that does not respond to the cluster info request is skipped with a message and has no row in the report.
* Health Detail text is written to the CSV without quoting, so a detail that contains commas will spill into extra columns.
* The report file is created in the current working directory and overwritten if one already exists for the same date.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Apps/DataHawk/datahawk_app_status.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
