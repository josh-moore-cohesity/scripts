# Protection Audit Report Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`audit_protection.py` takes a list of object names (VMs, hosts, databases and so on) and reports how each one is protected: the cluster it is protected on, the protection group, the backup type (environment), the policy and the policy's base retention. Optionally it also reports snapshot counts and the oldest and newest snapshot dates.

The script connects to Helios and finds each object with global search (`GET data-protect/search/objects`, API v2). The search result gives the cluster and protection group, and the script then lists the clusters with `cluster-mgmt/info`. For each object it connects to the object's cluster through Helios, reads the policy (`GET data-protect/policies`) and, with `-showsnaps`, the object's snapshots (`GET data-protect/objects/<id>/snapshots`). The results are written to a CSV file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `audit_protection.py`
* A Helios account with access to the clusters that protect the objects (an API key is recommended)

## Components

* `audit_protection.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module ([bseltz-cohesity/scripts](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity))

## Usage

### Objects named on the command line

Repeat `-o` for each object:

```
python audit_protection.py -i -o vm1 -o vm2
```

### Objects from a text file

Give a text file with one object name per line (blank lines are ignored):

```
python audit_protection.py -i -ol auditobjects.txt
```

`-o` and `-ol` can be combined.

### Include snapshot information

Add `-showsnaps` to also report the total snapshot count and the oldest and newest snapshot dates:

```
python audit_protection.py -i -ol auditobjects.txt -showsnaps
python audit_protection.py -i -o vm1 -o vm2 -showsnaps
```

### Choose the output folder

```
python audit_protection.py -i -ol auditobjects.txt -outputpath ./reports
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | Helios endpoint (optional, default is helios.cohesity.com) |
| -u, --username | Username (optional, default is helios) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -mcm, --mcm | Accepted but not used by the script (optional) |

### Objects

At least one object must be given with `-o` or `-ol`, otherwise the script prints `no Objects specified` and exits.

| Flag | Description |
| --- | --- |
| -o, --objectname | Name of an object to audit (optional, repeat for more than one) |
| -ol, --objectlist | Text file of object names, one per line (optional) |

### Output

| Flag | Description |
| --- | --- |
| -showsnaps, --showsnaps | Add snapshot count, oldest snapshot and newest snapshot to the report (optional) |
| -outputpath, --outputpath | Folder to write the CSV to (optional, default is ./AuditProtection). The folder is created if it does not exist |

## Output

The CSV is written to the output folder. When `-ol` is used, the file is named after the list file (`auditobjects.txt` gives `auditobjects.csv`). Otherwise it is named `audit-protection-<yyyy-mm-dd>.csv`. An existing file with the same name is overwritten. Rows are sorted alphabetically, and the last line of the file records when the report was run.

| Column | Description |
| --- | --- |
| Object | Name of the object, as returned by search |
| Cluster | Name of the cluster that protects the object |
| Protection Group | Name of the protection group |
| Backup Type | The object's environment, for example `kVMware` |
| Policy | Name of the protection group's policy |
| Retention | Base retention of the policy, for example `30 Days` |
| Total Snapshots | Only with `-showsnaps`. Number of snapshots found for the object |
| Oldest Snapshot | Only with `-showsnaps`. Date of the oldest snapshot for that protection group |
| Newest Snapshot | Only with `-showsnaps`. Date of the newest snapshot for that protection group (the column heading in the file is written with a leading space) |

Objects that cannot be reported normally get a short row instead:

| Row | Meaning |
| --- | --- |
| `<object>,NA` | Search returned nothing for that name |
| `<object>,Error Pulling Stats` | The search request failed |
| `<object>,Object ID Not Found` | The search result had no object ID |
| `<object>,<cluster>,<group>,<type>,<policy>,Cluster Disconnected` | The cluster is not connected to Helios, so the retention (and snapshots) could not be read |

## Notes

* The name is used as a search string, so it is not necessarily an exact match. Every object returned by the search that is protected by a protection group gets its own row, so a short name such as `vm1` can return several objects.
* Objects that are found but are not in any protection group produce no row at all.
* Only the first protection group of each protection record in the search result is reported (and used to look up the policy).
* A `%` in an object name is converted to `%25` before searching. Other special characters in a name (for example `&` or `#`) are not encoded and may stop the search from working.
* The Retention column is only the base (regular backup) retention of the policy. Extended retention, replication and archive retention are not included.
* With `-showsnaps`, one row is written for each protection group that has snapshots for the object. Total Snapshots is the total for the object across all groups, so the same number repeats on each of those rows. The Protection Group in those rows is taken from the snapshots. If the object has no snapshots, a row is written with a snapshot count of 0 and no dates.
* The snapshot request asks for `kRegular` and `kFull` run types.
* The script prints each result on screen as it goes. `-mcm` is accepted but has no effect, and there are no options for domain, password, MFA or `-noprompt`. Authentication is by the `-i` API key (stored or prompted by `pyhesity`) or by the user name and password prompt.
* Object names, policy names and the other values are written to the CSV as is, without quoting, so a name that contains a comma will shift the columns.

## Download

```bash
# download commands
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Protection%20Audit/audit_protection.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
# end download commands
```
