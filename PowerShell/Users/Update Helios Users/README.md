# Update or Query Helios SSO User Cluster Access Using PowerShell

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`update_helios_sso_user.ps1` adds or removes cluster access for Helios SSO (IdP) users, or reports which clusters a user can access. It reads the SSO principals from Helios (`idps/principals`), changes the user's cluster list, and writes the change back with a PUT to `idps/principals/<sid>`.

## Requirements

* Windows PowerShell 5.1+ or PowerShell 7+ (`pwsh`)
* [`cohesity-api.ps1`](https://github.com/bseltz-cohesity/scripts/tree/master/powershell/cohesity-api) in the same directory as `update_helios_sso_user.ps1`
* A Helios API key
* Run the script from the folder that contains `update_helios_sso_user.ps1` and `cohesity-api.ps1`

## Components

* `update_helios_sso_user.ps1` - the main script
* `cohesity-api.ps1` - the Cohesity REST API helper module

## Add Cluster Access

### Add a cluster to a user's access

```
.\update_helios_sso_user.ps1 -usernames user1@company.com -clusternames cluster1 -action add
```

### Add multiple clusters to multiple users

```
.\update_helios_sso_user.ps1 -usernames user1@company.com,user2@company.com -clusternames cluster1,cluster2 -action add
```

### Add all clusters (current clusters and clusters added later)

```
.\update_helios_sso_user.ps1 -usernames user1@company.com -clusternames all -action add
```

### Use text files of users and clusters

```
.\update_helios_sso_user.ps1 -userlist userlist.txt -clusterlist clusternames.txt -action add
```

## Remove Cluster Access

### Remove a cluster from a user's access

```
.\update_helios_sso_user.ps1 -usernames user1@company.com -clusternames cluster1 -action remove
```

## Query Cluster Access

### Show which clusters a user can access

```
.\update_helios_sso_user.ps1 -usernames user1@company.com -action query
```

## Parameters

The script has no authentication parameters: it connects to Helios using an API key (`apiauth -apiKeyAuthentication 1`).

| Flag | Description |
|---|---|
| `-action` | (required) `Add`, `Remove` or `Query` |
| `-usernames` | (required unless `-userlist`) one or more Helios SSO user names, comma separated |
| `-userlist` | (required unless `-usernames`) text file of user names, one per line. The script exits if the file is not found |
| `-clusternames` | (required for Add/Remove unless `-clusterlist`) one or more cluster names, comma separated. Use `all` with `-action add` to grant access to all clusters |
| `-clusterlist` | (required for Add/Remove unless `-clusternames`) text file of cluster names, one per line. The script exits if the file is not found |

## Notes

* The user name must match the SSO principal name in Helios exactly (users that are not found are reported and skipped), and cluster names must match the names of clusters connected to Helios.
* `-usernames` and `-clusternames` take names, not file names. To read names from a text file use `-userlist` and `-clusterlist`.
* `-clusternames all` with `-action remove` is refused. A user who already has all-cluster access is skipped on `add`.
* Removing a cluster from a user who currently has all-cluster access converts the user to an explicit list of every other cluster that is currently connected to Helios.
* Add and Remove submit an update for every user that is found, even if no change was made for that user (for example, when the cluster name was not found).
* Query lists the cluster names a user can access, or reports that the user has all-cluster access.
* The "Adding ... for <user>" console messages may print the whole `-usernames` list rather than the current user; this is cosmetic.
* The script sources `cohesity-api.ps1` from both the script folder and the current directory, which is why it should be run from the script folder.

## Download
    curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/PowerShell/Users/Update%20Helios%20Users/update_helios_sso_user.ps1
    curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/powershell/cohesity-api/cohesity-api.ps1
