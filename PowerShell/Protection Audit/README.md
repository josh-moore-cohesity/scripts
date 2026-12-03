# Audit Protection of Objects Using PowerShell

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`audit_protection.ps1` reports how one or more named objects (for example VMs or servers) are protected. For each object it searches Helios (`data-protect/search/objects`), finds the object's protection group and cluster, connects to that cluster through Helios, looks up the protection policy and its backup retention, and writes the results to a CSV file. Optionally it also reports the snapshot count and the oldest and newest snapshot dates (`-showsnaps`).

## Requirements

* Windows PowerShell 5.1+ or PowerShell 7+ (`pwsh`)
* [`cohesity-api.ps1`](https://github.com/bseltz-cohesity/scripts/tree/master/powershell/cohesity-api) in the same directory as `audit_protection.ps1`
* A Helios API key
* Run the script from the folder that contains `audit_protection.ps1` and `cohesity-api.ps1`

## Components

* `audit_protection.ps1` - the main script
* `cohesity-api.ps1` - the Cohesity REST API helper module

## Usage

### Audit a list of objects given on the command line

```
.\audit_protection.ps1 -objectnames vm1,vm2,vm3
```

### Audit objects listed in a text file (one name per line)

```
.\audit_protection.ps1 -objectlist auditobjects.txt
```

### Include snapshot information

```
.\audit_protection.ps1 -objectlist auditobjects.txt -showsnaps
```

## Parameters

At least one object must be supplied with `-objectnames` or `-objectlist`; otherwise the script prints "No objects to audit" and exits. Both can be used together. The script has no authentication parameters: it connects to Helios using an API key (`apiauth -apiKeyAuthentication 1`).

| Flag | Description |
|---|---|
| `-objectnames` | (optional) one or more object names to audit, comma separated |
| `-objectlist` | (optional) text file of object names, one per line. The script exits if the file is not found |
| `-showsnaps` | (optional) add the snapshot count and the oldest and newest snapshot dates to the report |

## Output

Each object is printed to the screen and written to a CSV file in the same folder as the script.

* With `-objectlist`, the file is named after the list file with `.csv` appended (for example `auditobjects.txt.csv`).
* Otherwise the file is named `audit-protection-<yyyy-MM-dd>.csv`.

An existing file with the same name is overwritten. The columns are:

`Object,Cluster,Protection Group,Backup Type,Policy,Retention`

With `-showsnaps`, the columns `Total Snapshots,Oldest Snapshot,Newest Snapshot` are added (an object with no snapshots shows `0` and `NA` for the dates). The retention value is the duration and unit of the policy's regular backup retention (for example `30 Days`). Objects with no protection group are written as `<object>,No Backup Found`. A line stating when the report was run is appended at the end of the file.

## Notes

* The object search uses the name as a search string and only the first 5 matches are requested, so a short name that matches many objects may not return the object you intended.
* Only the policy's regular backup retention is reported (not extended retention or replication/archival retention).
* Snapshot counts are taken from the cluster that protects the object, and the oldest/newest dates assume the snapshots are returned in ascending date order. Treat the snapshot columns as unverified for objects with unusual run histories.
* If an object is protected by more than one protection group or on more than one cluster, check the output carefully; the script resolves the cluster from the first protection info entry.
* Values are written without CSV quoting, so a name that contains a comma will shift the columns.
* The script sources `cohesity-api.ps1` from both the script folder and the current directory, which is why it should be run from the script folder.

## Download
    curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/PowerShell/Protection%20Audit/audit_protection.ps1
    curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/powershell/cohesity-api/cohesity-api.ps1
