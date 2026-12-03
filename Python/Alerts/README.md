# Resolve Cohesity Alerts in Bulk

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`resolve_alerts.py` lists the unresolved alerts on one or more Cohesity clusters, optionally filtered by severity, alert type and age, and optionally resolves all of the alerts that match. For each cluster it reads the alerts (`GET alerts?maxAlerts=1000`), drops alerts that are already resolved, applies the filters you supply, prints the matching alerts, and, only when a resolution text is supplied with `-r`, resolves them in a single call (`POST alertResolutions`). It connects through Helios (default) or MCM using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `resolve_alerts.py`

## Components

* `resolve_alerts.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## List Alerts (no changes made)

If `-r` is omitted the script only lists the matching alerts. Use this first to confirm the filters select what you expect.

```
python resolve_alerts.py -k -c mycluster -s kCritical -o 7 -t 1234
```

Output is `Total <count>` followed by one tab-separated line per alert: alert type, severity and alert description.

## Resolve Alerts on a Single Cluster

All of the alerts that match the filters are resolved, and the `-r` text is used as both the resolution summary and the resolution details:

```
python resolve_alerts.py -k -c mycluster -s kCritical -o 7 -t 1234 -r "Resolved by script"
```

## Resolve Alerts on Multiple Clusters

Repeat `-c`, use a text file of cluster names (one per line), or both:

```
python resolve_alerts.py -k -c mycluster1 -c mycluster2 -o 30 -r "Resolved by script"
python resolve_alerts.py -k -cl clusters.txt -o 30 -r "Resolved by script"
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint, MCM or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -k, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |

### Cluster Selection

At least one cluster must be given with `-c` or `-cl`, otherwise the script prints `no clusters specified` and exits.

| Flag | Description |
| --- | --- |
| -c, --clustername | Cluster to process (repeat the flag for more than one). Required unless -cl is used |
| -cl, --clusters | Text file of clusters to process (one per line). Required unless -c is used |

### Alert Filters

All filters are optional and are combined (an alert must match every filter that is supplied).

| Flag | Description |
| --- | --- |
| -s, --severity | Only alerts with this severity. Compared case-insensitively against the severity value returned by the API (for example kCritical) |
| -t, --alerttype | Only alerts with this numeric alert type (integer) |
| -o, --olderthan | Only alerts whose most recent occurrence is more than this many days old (default is 0, which matches every unresolved alert) |

### Resolution

| Flag | Description |
| --- | --- |
| -r, --resolution | Resolution text. If supplied, every alert that matches the filters is resolved with this text. If omitted, nothing is changed |

## Notes

* Without `-r` the script is read-only. With `-r` it resolves every alert in the list it just printed, with no confirmation prompt.
* Only the first 1000 alerts returned by each cluster are considered (`maxAlerts=1000`). Run the script again to pick up the rest.
* Alerts that are already resolved are always excluded.
* If no alerts match the filters on a cluster, nothing is sent to the resolution API, even when `-r` is supplied.
* The cluster list is required even when connecting directly to a cluster with `-v`. In that case no cluster is selected: the alert query simply runs against the connected cluster once for each name listed, so give a single dummy name.
* When connecting through Helios or MCM the script exits if it cannot select one of the named clusters.
* The script has no `-i` flag. Use `-k` to authenticate with an API key.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Alerts/resolve_alerts.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
