# Protected Objects Inventory Report Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`protectedObjects.py` writes an inventory of the protected objects on one or more Cohesity clusters. For every active protection group it lists each object that appears in the group's recent runs, along with the object's parent, size, policy, last backup date and status, and a text summary of the policy's schedules and retentions (incremental, full, log, retries, replication and archive).

The script reads the protection sources (`GET protectionSources`), the policies (`GET data-protect/policies`), the protection groups (`GET data-protect/protection-groups`) and the last 7 runs of each active group (`GET data-protect/protection-groups/<id>/runs`, with object details). One CSV is written for each cluster.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `protectedObjects.py`
* A Helios account (an API key is recommended) or a Cohesity cluster login with permission to read protection groups, policies and runs

## Components

* `protectedObjects.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module ([bseltz-cohesity/scripts](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity))

## Usage

### Through Helios

Repeat `-c` for each cluster:

```
python protectedObjects.py -i -c cluster1
python protectedObjects.py -i -c cluster1 -c cluster2
```

### Clusters from a text file

Give a text file with one cluster name per line:

```
python protectedObjects.py -i -cl clusters.txt
```

`-c` and `-cl` can be combined.

### Directly to a cluster

Set `-v` to the cluster name or address. A value for `-c` is still required by the script, but when you are not connecting through Helios it is only used to satisfy that check:

```
python protectedObjects.py -v mycluster -u myuser -d mydomain -c mycluster
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | Helios endpoint or cluster to connect to (optional, default is helios.cohesity.com) |
| -u, --username | Username (optional, default is helios) |
| -d, --domain | Domain (optional, default is local) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -p, --password | Password or API key (optional, will prompt if omitted) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -mcm, --mcm | Connect through Helios (optional). Helios mode is also used automatically when `-v` is helios.cohesity.com |
| -m, --mfacode | MFA code (optional). See Notes |
| -e, --emailmfacode | Email an MFA code (optional). See Notes |

### Cluster selection

At least one cluster must be given with `-c` or `-cl`, otherwise the script prints `no clusters specified` and exits.

| Flag | Description |
| --- | --- |
| -c, --clustername | Cluster name (optional, repeat the flag for more than one cluster) |
| -cl, --clusters | Text file of cluster names, one per line (optional) |

## Output

One CSV file is written per cluster, in the current directory, named `protectedObjectInventory-<cluster name>-<yyyy-mm-dd>.csv`. An existing file with the same name is overwritten. Rows are sorted alphabetically (so by cluster name, then protection group name, then the rest).

| Column | Description |
| --- | --- |
| Cluster Name | Name of the cluster |
| Job Name | Protection group name |
| Environment | Environment of the object, without the leading `k` (for example `VMware`) |
| Parent | Name of the object's parent, or the object's own name if no parent is found. Commas in the name are replaced with semicolons |
| Object Name | Name of the object |
| Object Type | Object type, without the leading `k` |
| Object Size (MiB) | Logical size of the object in MiB, from the most recent run that reports a size (0 if none does) |
| Policy Name | Name of the protection group's policy |
| Direct Archive | `True` if the protection group has direct cloud archive enabled, otherwise `False` |
| Last Backup | Date of the most recent run (see Notes) |
| Last Status | Status of the object's most recent snapshot, without the leading `k` |
| Last Run Type | Run type of the run that status came from, without the leading `k` |
| Job Paused | `True` or `False` |
| Indexed | `Enabled`, `Disabled`, or `N/A` if the protection group has no indexing setting |
| Start Time | Protection group start time as `HH:MM`, or `N/A` |
| Time Zone | Time zone of the start time |
| QoS Policy | QoS policy of the protection group, or `-` if none is set |
| Priority | Protection group priority, without the leading `k` |
| Full SLA | Full backup SLA in minutes (blank if not set) |
| Incremental SLA | Incremental backup SLA in minutes (blank if not set) |
| Incremental Schedule | Policy incremental schedule and retention, for example `Every 1 Days keep for 30 Days;`. Extended retention entries are also added here, prefixed with `Extend` |
| Full Schedule | Policy full backup schedule and retention |
| Log Schedule | Policy log backup frequency and retention |
| Retries | Policy retry setting, for example `3 times every 5 minutes` |
| Replication Schedule | Replication targets, frequency and retention |
| Archive Schedule | Archive targets, frequency and retention |

Data lock settings in the policy are appended to the retention text as `: datalock for <n> <unit>`.

## Notes

* Only active protection groups are reported. Paused groups are included, and the Job Paused column shows `True`.
* Objects are taken from the last 7 runs of each protection group. An object that does not appear in those runs, or whose runs have no local snapshot information, is not in the report. A group with no runs produces no rows.
* Protection groups whose policy cannot be found are skipped.
* Last Backup is the start time of the newest log backup run among the last 7 runs if there is one, otherwise the newest run of any type. For groups with log backups it is therefore the last log backup, not the last full or incremental backup.
* Last Status and Last Run Type come from the newest of the 7 runs that contains the object.
* The Parent column is looked up from the object's source ID, first among the objects of the same group and then among the top-level protection sources. If it is not found, the object's own name is shown.
* Object, group and policy names are written to the CSV without quoting, so a name that contains a comma will shift the columns.
* When not connecting through Helios, `-c` is still required because the script insists on at least one cluster name. The name is not used to select a cluster, and if several are given the same cluster is reported once for each, writing the same file again.
* When connecting through Helios, the script stops with an error if a cluster cannot be selected, and clusters after it are not processed.
* `-m` and `-e` are accepted but are not passed to the authentication call, so MFA codes given on the command line have no effect.

## Download

```bash
# download commands
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Reports/Protected%20Objects/protectedObjects.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
# end download commands
```
