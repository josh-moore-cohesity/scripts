# Cohesity Agent Source Registrations Report Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`agent_source_registrations.py` reports every agent based source registration on every cluster connected to Helios, with its registration status and agent version. For each cluster it reads the registered sources (`protectionSources/registrationInfo`), keeps the ones that are registered through a Cohesity Agent, and writes one CSV row per source. The agent report (`reports/agents`) is used to add agent health, port and certificate details.

The script connects through Helios and selects each cluster in turn. By default it reports on all clusters that are connected to Helios (the cluster list comes from `cluster-mgmt/info`). Clusters that are not connected to Helios are skipped.

Compare with [Agent Summary](../Agent%20Summary), which reports on the agents themselves (one row per agent host) rather than on source registrations.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `agent_source_registrations.py`
* A Helios account with access to the clusters (an API key is recommended)

## Components

* `agent_source_registrations.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module ([bseltz-cohesity/scripts](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity))

## Usage

### All clusters connected to Helios

```
python agent_source_registrations.py -i -np
```

### One or more clusters

```
python agent_source_registrations.py -i -np -c cluster1
python agent_source_registrations.py -i -np -c cluster1 cluster2
```

### Clusters from a text file

Give a text file with one cluster name per line:

```
python agent_source_registrations.py -i -np -cl clusters.txt
```

`-c` and `-cl` can be combined.

### Only problem registrations

Report only sources with a registration problem or an unhealthy agent:

```
python agent_source_registrations.py -i -np -unhealthy
```

### Specific environments

Override the list of agent based environments:

```
python agent_source_registrations.py -i -np -env kPhysical kSQL
```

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

If neither `-c` nor `-cl` is given, every cluster connected to Helios is reported on.

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names, separated by spaces (optional) |
| -cl, --clusters | Text file of cluster names, one per line (optional) |

### Report options

| Flag | Description |
| --- | --- |
| -env, --environments | One or more environments to treat as agent based (optional, replaces the default list) |
| -unhealthy, --unhealthy | Only report sources with a registration status other than finished/scheduled/refreshing, or an agent health other than healthy (optional) |
| -outputpath, --outputpath | Folder for the CSV file (optional, default is `./Results`, created if it does not exist) |

## Agent based environments

A registered source is included if its environment is in the list below, or if the source reports one or more agents. Use `-env` to replace the list.

| Environment | Source type |
| --- | --- |
| kPhysical | Physical servers |
| kPhysicalFiles | Physical file based servers |
| kSQL | Microsoft SQL Server |
| kOracle | Oracle |
| kExchange | Microsoft Exchange |
| kAD | Active Directory |
| kSybase | SAP ASE (Sybase) |
| kIbmDb2 | IBM Db2 |
| kUDA | Universal Data Adapter |

## Output

The report is written to `<outputpath>/agent_source_registrations-<yyyy-mm-dd>.csv`. An existing file from the same day is overwritten. Values are quoted where needed.

| Column | Description |
| --- | --- |
| Cluster Name | Name of the cluster |
| Cluster Version | Cluster software version |
| Source Name | Name of the registered source |
| Source ID | ID of the registered source |
| Environment | Environment of the registered source |
| Registered Apps | Applications registered on the host with their authentication status, for example `kSQL (Finished)` |
| OS / Host Type | Operating system or host type of the source |
| Agent Version | Version of the Cohesity Agent on the host |
| Agent Upgradability | Whether the agent can be upgraded |
| Registration Status | Authentication status of the registration |
| Registration Error | Authentication or refresh error message, if any |
| Registered | Date and time the source was registered |
| Agent Upgrade Status | Status of any agent upgrade |
| Agent Health | Agent health status (from the agent report) |
| Agent Port | Agent port (from the agent report) |
| Certificate Status | Status of the agent certificate (from the agent report) |
| Certificate Expiry | Expiry date and time of the agent certificate (from the agent report) |

Clusters that cannot be reported on get a row with the cluster name and a message in the Registration Error column:

| Message | Meaning |
| --- | --- |
| `Unable to access cluster through Helios` | The cluster could not be selected in Helios |
| `API Error` | The cluster information request failed |
| `Error getting source registrations` | The source registration request failed |

At the end of the run the script prints the number of registrations found, a count of sources by registration status and a count of sources by agent version.

## Notes

* Sources are sorted by cluster name, then source name.
* A source with more than one agent gets one row per agent.
* Agent health, port and certificate columns come from the agent report and are matched to the source by name. They are blank if no agent report entry matches the source name.
* Sources with no agent details in the registration still get a row. Agent Version and Agent Upgradability are then filled from the agent report if a match is found, and are otherwise blank.

## Download

```bash
# download commands
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Reports/Agents/agent_source_registrations.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
# end download commands
```
