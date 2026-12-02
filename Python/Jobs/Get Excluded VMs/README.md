# Get Excluded VMs, or Check Specific VMs for Exclusions

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`get_excluded_vms.py` works in two modes:

* **Cluster mode** (no `-vm` / `-vl`): lists the VMware VMs that are excluded from each protection job on one or more clusters, along with each VM's VMware tags.
* **VM check mode** (`-vm` / `-vl`): takes a list of VMs and shows the full picture for each one: every protection group that excludes it (explicitly, through a parent object such as a folder or host, or by tag), the active protection group it is actually protected in, its last backup, and its VM tags.

Both modes connect through Helios (or a cluster directly) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper. VM check mode starts with a Helios global search (`data-protect/search/objects`) so that only the clusters that know about each VM are queried.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `get_excluded_vms.py`
* VM check mode requires a Helios connection

## Components

* `get_excluded_vms.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Cluster Mode

List the excluded VMs for every cluster connected to Helios:

```
python get_excluded_vms.py -v helios.cohesity.com -i
```

List the excluded VMs for specific clusters:

```
python get_excluded_vms.py -v helios.cohesity.com -i -c clustername1 -c clustername2
python get_excluded_vms.py -v helios.cohesity.com -i -cl clusterlist.txt
```

Output is written to `excluded-vms-<date>.csv` with the columns `Cluster Name, Job Name, VM Name, VMware Tags`.

## VM Check Mode

Check one or more VMs by name:

```
python get_excluded_vms.py -v helios.cohesity.com -i -vm vm1 -vm vm2
```

Check a list of VMs (one name per line):

```
python get_excluded_vms.py -v helios.cohesity.com -i -vl vmlist.txt
```

Limit the check to specific clusters:

```
python get_excluded_vms.py -v helios.cohesity.com -i -vl vmlist.txt -c clustername1 -c clustername2
```

For each VM the script reports:

| Item | Description |
| --- | --- |
| Exclusions | Each protection group that excludes the VM: the cluster, the type (`Explicit`, `Explicit (parent object)` or `Tag`) and what excluded it (the parent object name or the tag) |
| Protected in | The active protection groups (`isActive` = true) that protect the VM. Inactive groups (replicas / failover-ready copies) are ignored |
| Last backup | Date, cluster and job of the most recent backup on any cluster, whether or not the VM is still in an active protection group |
| VM tags | The VM's tags |

Example output:

```
Checking clusters
  coh-p-atl-az1-cl1   1 VM, 1 excluded
  coh-p-atl-lz1-cl1   1 VM, 0 excluded
  coh-p-las-az1-cl1   1 VM (replica only, nothing to check)

Results

  p1093306  [Excluded]
      Exclusions:    VM-PG04-ATL-W1-18-20 (coh-p-atl-az1-cl1): Explicit - VM excluded directly
                     VM-PG07-ATL-W1-26-99 (coh-p-atl-az1-cl1): Explicit (parent object) - USEPR-AZ1W1-12
      Protected in:  VM-PG02-ATL-W1-11-14 (coh-p-atl-az1-cl1)
      Last backup:   2026-12-01 11:30  (coh-p-atl-az1-cl1, VM-PG02-ATL-W1-11-14)
      VM tags:       prod
                     production
      Notes:         replica only on: coh-p-las-az1-cl1
```

Two CSV files are written:

* `vm-exclusion-check-summary-<date-time>.csv` - one row per VM (exclusion status, exclusions, protected in, last backup, last backup cluster and job, VM tags, vCenter, clusters searched, clusters not verified, replica only on)
* `vm-exclusion-check-details-<date-time>.csv` - one row per exclusion (VM, cluster, protection group, environment, exclusion type, excluded by)

### Exclusion Status

| Status | Meaning |
| --- | --- |
| Excluded | The VM is excluded from at least one active protection group |
| Not excluded | The VM was found and no active protection group excludes it |
| Not verified | The VM was found by Helios search but could not be fully checked on at least one cluster (see `Clusters Not Verified`) |
| Replica only | The VM exists only as a replica on the clusters found, so there is no protection group to check |
| Not found | The VM was not found in Helios |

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
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | Cluster to check (repeat the flag for more than one). Optional |
| -cl, --clusters | Text file of clusters to check (one per line). Optional |

### VM Check Mode

| Flag | Description |
| --- | --- |
| -vm, --vmname | VM to check (repeat the flag for more than one). Either -vm or -vl switches the script into VM check mode |
| -vl, --vmlist | Text file of VMs to check (one per line) |
| -debug, --debug | Print extra detail on each lookup (useful when a field comes back blank) |

### Output

| Flag | Description |
| --- | --- |
| -outputpath, --outputpath | Folder for the CSV files (default is ./ExcludedVMs) |

## Notes

* In VM check mode, `-c` / `-cl` only narrow the clusters that the Helios search results are checked against. Without them, every cluster that knows the VM is checked.
* A VM name matches on its full name or its short name (the part before the first dot), case-insensitive. A listed `vm1` matches `vm1.example.com`, but a listed fully qualified name will not match a VM registered under its short name.
* Tag exclusions are only reported for VMs within the scope of the protection group. A tag exclusion that lists several tags in one group matches a VM only when it has all of them.
* Protection groups that are not active (`isActive` = false) are skipped everywhere in VM check mode, since they are replica or failover-ready copies of the live group.
* Very large vCenters can exceed the API message size limit when the whole source tree is requested. The script handles this automatically by looking up only the requested VMs, so no action is needed.
* The last backup date is read from the object's snapshots (which includes replicated copies and snapshots left behind after a VM was excluded or removed from a group). If that returns nothing, the script falls back to the recent runs of the VM's active groups, then to a cluster-side VM search. If the date is blank for a VM you know is backed up, run with `-debug` to see which lookup returned nothing.
* A cluster marked `Replica only` has the VM only as a replicated copy, with no registered source, so there are no exclusions to check there. The VM's last backup can still come from that cluster.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/Get%20Excluded%20VMs/get_excluded_vms.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
