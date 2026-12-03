# Audit Helios Users and Cluster Local Users Using PowerShell

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

This folder contains two reporting scripts. `Audit_User_Login.ps1` lists every Helios user with their last Helios login date, role and cluster access, using the Helios users list and the Helios audit log (`audit-logs` filtered on the `login` action). `Local_Users.ps1` connects to each cluster registered in Helios in turn and lists the users that cluster returns from its `users` API. Both write a CSV file.

## Requirements

* Windows PowerShell 5.1+ or PowerShell 7+ (`pwsh`)
* [`cohesity-api.ps1`](https://github.com/bseltz-cohesity/scripts/tree/master/powershell/cohesity-api) in the same directory as the scripts
* A Helios API key

## Components

* `Audit_User_Login.ps1` - Helios users, last login and cluster access
* `Local_Users.ps1` - users on each cluster connected to Helios
* `cohesity-api.ps1` - the Cohesity REST API helper module

## Helios User Last Login

```
.\Audit_User_Login.ps1
```

The script takes no parameters and authenticates with an API key (`apiauth -apiKeyAuthentication 1`). It first prints the date of the oldest login record it retrieved from the audit log (up to 5000 login records are requested), pauses for 5 seconds, then reports on each user, sorted by user name. The last login is the first Helios login record found for that user name.

Output is written to `user_audit.csv` in the script folder (overwritten on each run) with the header:

`Username,Domain,Last Login,Role,Total Clusters,Accessible Clusters`

Each row also ends with an additional field containing the comma-separated names of the clusters the user can access. Users with no login in the retrieved audit records show `NA` as the last login.

## Cluster Local Users

```
.\Local_Users.ps1
```

The script takes no parameters and authenticates with an API key. For each cluster returned by `heliosClusters` it selects that cluster and lists its users. Output is written to `local_user_audit.csv` in the script folder (overwritten on each run) with the columns:

`Cluster,Username,Email,Domain,Role`

## Notes

* Neither script has command-line parameters; both connect to Helios using the default settings of `cohesity-api.ps1`.
* `Last Login` is limited to the retained audit log. If a user's last login is older than the 5000 most recent login records, it is reported as `NA`. The "Oldest record" date printed at start shows how far back the data goes.
* In `user_audit.csv`, `Total Clusters` is the number of clusters connected to Helios and `Accessible Clusters` is the number the user can access. The cluster names are written after the last header column, and because they are comma-separated and unquoted they spill across additional columns.
* Values are written without CSV quoting, so a value that contains a comma will shift the columns.
* `Local_Users.ps1` writes every user the cluster returns; use the `Domain` column to tell local users from directory (AD/LDAP) users.

## Download
    curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/PowerShell/User%20Audit/Audit_User_Login.ps1
    curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/PowerShell/User%20Audit/Local_Users.ps1
    curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/powershell/cohesity-api/cohesity-api.ps1
