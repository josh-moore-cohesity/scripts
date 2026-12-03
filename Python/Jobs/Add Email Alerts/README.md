# Append Alert Recipients to VMware Protection Groups

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`append-vmware-pg-alert-recipients.py` adds one or more email addresses to the alert recipients of every active VMware protection group on the specified clusters. Existing recipients are kept; an address is only added if it is not already on the group. For each group the script reads the protection group through the v2 `data-protect/protection-groups` API, appends the new addresses to `alertPolicy.alertTargets` (language `en-us`, recipient type `kTo`) and writes the group back with a PUT. It uses the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper and connects through Helios.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `append-vmware-pg-alert-recipients.py`
* A Helios (or MCM) connection

## Components

* `append-vmware-pg-alert-recipients.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Single Cluster

```
python append-vmware-pg-alert-recipients.py -i -c clusterA -ea user1@company.com -ea user2@company.com
```

### Multiple Clusters

```
python append-vmware-pg-alert-recipients.py -i -c clusterA clusterB -ea user1@company.com
```

### Clusters From a List File

One cluster name per line:

```
python append-vmware-pg-alert-recipients.py -i -cl clusterlist.txt -ea user1@company.com
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names to update (space separated). Required unless -cl is used |
| -cl, --clusters | Text file of cluster names (one per line). Required unless -c is used |

### Alert Recipients

| Flag | Description |
| --- | --- |
| -ea, --emailalerts | Email address to add as an alert recipient. Repeat the flag for more than one address. Optional, but see Notes |

## Notes

* Only protection groups that are VMware (`kVMware`), active and not deleted are processed. Other environments and inactive (replica) groups are left alone.
* The script never removes recipients. Addresses are compared to the existing recipients case-insensitively, so `User1@company.com` and `user1@company.com` are treated as the same address.
* A protection group is only written back (PUT) when at least one new address was added to it. Groups that already have all the addresses, and every group when `-ea` is not used, are left untouched. A group with no alert policy or alert targets gets the new addresses as its first recipients.
* The script does not check the result of each update. A group that fails to update is not reported, so verify the alert settings afterwards on a few groups.
* The change is applied to every active VMware protection group on each cluster you list, so test on a single cluster first.
* If a cluster is not connected to Helios, the script prints a message and skips it.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/Add%20Email%20Alerts/append-vmware-pg-alert-recipients.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
