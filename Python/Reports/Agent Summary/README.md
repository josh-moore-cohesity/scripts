# Cohesity Agent Summary Report Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`agent_summary.py` reports the agent version and related details for every registered source that uses the Cohesity Agent. For each selected cluster it reads the cluster software version and the agent report (`reports/agents`) and writes one CSV row per agent: host, operating system, health, agent version, upgradability, certificate details and agent port.

The script connects through Helios and selects each cluster in turn. Use `-c all` to report on every cluster registered in Helios (the cluster list comes from `cluster-mgmt/info`).

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `agent_summary.py`
* A Helios account with access to the clusters (an API key is recommended)

## Components

* `agent_summary.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module ([bseltz-cohesity/scripts](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity))

## Usage

### One or more clusters

```
python agent_summary.py -i -c cluster1
python agent_summary.py -i -c cluster1 cluster2
```

### Clusters from a text file

Give a text file with one cluster name per line:

```
python agent_summary.py -i -cl clusters.txt
```

`-c` and `-cl` can be combined.

### All clusters in Helios

```
python agent_summary.py -i -c all
```

Clusters that are connected to Helios are queried. Clusters that are not connected are listed in the report as `Disconnected From Helios`.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | Helios endpoint (optional, default is helios.cohesity.com) |
| -u, --username | Username (optional, default is helios) |
| -d, --domain | Domain (optional, default is local) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -pwd, --password | Password or API key (optional, will prompt if omitted) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -m, --mfacode | MFA code (optional) |
| -e, --emailmfacode | Email an MFA code (optional) |
| -mcm, --mcm | Connect through Helios (optional) |

### Cluster selection

At least one cluster must be given with `-c` or `-cl`, otherwise the script prints `no clusters specified` and exits.

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names, separated by spaces. Use `all` for every cluster in Helios (optional) |
| -cl, --clusters | Text file of cluster names, one per line (optional) |

## Output

The report is written to `agent-summary-<yyyy-mm-dd>.csv` in the current directory. An existing file from the same day is overwritten.

| Column | Description |
| --- | --- |
| Cluster Name | Name of the cluster |
| Host | Host address reported by the agent (`hostIp`) |
| OS Type | Operating system type of the host |
| Health | Agent health status |
| Cluster Version | Cluster software version |
| Agent Version | Version of the Cohesity Agent on the host |
| Upgradability | Whether the agent can be upgraded |
| Certficate Issuer | Issuer of the agent certificate (spelled this way in the script's header row) |
| Certificate Status | Status of the agent certificate |
| Certificate Expiry | Expiry date and time of the agent certificate |
| Port | Agent port |

Clusters that cannot be reported on get a short row with the cluster name followed by a message:

| Message | Meaning |
| --- | --- |
| `Disconnected From Helios` | Only with `-c all`. The cluster is not connected to Helios |
| `API Error` | The cluster information request failed |
| `No Agents Registered` | The cluster has no agents in its agent report |

## Notes

* Rows are written in the order the clusters are processed. With `-c all`, the disconnected clusters are listed first.
* `all` is only recognized when it is the first cluster name given (for example `-c all`, or the first line of a cluster file). Placed after another name it is treated as a cluster called `all`.
* With `-c all` the cluster list is read from Helios, so the script must be connected to Helios. Named clusters are also selected through Helios.
* If a named cluster cannot be selected (for example a wrong name), the script prints the cluster name and moves on to the next one without adding a row to the report.
* The column headings are written exactly as the script defines them, including the spelling "Certficate Issuer" and a leading space before "Health".
* Values are written to the CSV without quoting.

## Download

```bash
# download commands
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Reports/Agent%20Summary/agent_summary.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
# end download commands
```
