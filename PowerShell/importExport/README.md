# Export Cohesity Cluster Configuration Through Helios Using PowerShell

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`exportConfigurationV2_helios.ps1` exports the configuration of one or more Cohesity clusters to local JSON files, connecting to each cluster through Helios. It is a modified version of bseltz-cohesity's [exportConfigurationV2.ps1](https://github.com/bseltz-cohesity/scripts/blob/master/powershell/importExport/exportConfigurationV2.ps1), changed so that it can run through Helios. It reads cluster, networking, access management, copy target, data protection and file services settings from the cluster REST APIs (v1, plus the v2 `data-protect/policies` and `data-protect/protection-groups` endpoints) and saves each result as a file. The script only exports; it does not import anything.

## Requirements

* Windows PowerShell 5.1+ or PowerShell 7+ (`pwsh`)
* [`cohesity-api.ps1`](https://github.com/bseltz-cohesity/scripts/tree/master/powershell/cohesity-api) in the same directory as `exportConfigurationV2_helios.ps1`
* A Helios API key (or other Helios credentials) with read access to the clusters

## Components

* `exportConfigurationV2_helios.ps1` - the main script
* `cohesity-api.ps1` - the Cohesity REST API helper module

## Usage

### Export one cluster

```
.\exportConfigurationV2_helios.ps1 -clusterName cluster1 -useApiKey
```

### Export several clusters

```
.\exportConfigurationV2_helios.ps1 -clusterName cluster1,cluster2 -useApiKey
```

### Export clusters listed in a text file

```
.\exportConfigurationV2_helios.ps1 -clusterList .\clusterlist.txt -useApiKey
```

### Choose the export folder

```
.\exportConfigurationV2_helios.ps1 -clusterName cluster1 -useApiKey -configFolder D:\clusterExports
```

## Authentication Parameters

| Flag | Description |
|---|---|
| `-vip` | (optional) name or IP to connect to (defaults to `helios.cohesity.com`) |
| `-username` | (optional) name of user to connect with (defaults to `helios`) |
| `-domain` | (optional) your AD domain (defaults to `local`) |
| `-tenant` | (optional) organization to impersonate |
| `-useApiKey` | (optional) use an API key for authentication |
| `-password` | (optional) will use cached password/key or will be prompted |
| `-noPrompt` | (optional) do not prompt for password |
| `-mfaCode` | (optional) TOTP MFA code |
| `-emailMfaCode` | (optional) send MFA code via email (declared by the script but not passed to the authentication call) |
| `-mcm` | (optional) connect through Helios/MCM |

## Cluster Selection and Output Parameters

| Flag | Description |
|---|---|
| `-clusterName` | (required unless `-clusterList`) one or more cluster names to export, comma separated |
| `-clusterList` | (required unless `-clusterName`) text file of cluster names, one per line |
| `-configFolder` | (optional) folder to write the export to (defaults to `./configExports`) |

## Output

For each cluster a subfolder named after the cluster is created under `-configFolder`. Existing files with the same names are overwritten. The files written are:

* Cluster: `cluster.json`, `clusterSummary.txt` (name, id, version, node count, domain names, DNS servers), `storageDomains.json`, `clusterPartitions.json`, `smtp.json`, `snmp.json`
* Networking: `interfaceGroups.json`, `vlans.json`, `hosts.json`
* Access management: `activeDirectory.json`, `idps.json`, `ldapProvider.json`, `roles.json`, `users.json`, `groups.json`
* Copy targets: `remoteClusters.json`, `vaults.json`
* Data protection: `sources.json`, `policies.json`, `jobs.json` (protection groups)
* File services: `views.json`, `globalWhitelist.json` (external client subnets), `shares.json`

## Notes

* The default `-configFolder` is relative to the directory you run the script from, not the script folder.
* The export includes user, role, directory service and identity provider configuration, so store the output folder securely.
* The script authenticates once and then selects each cluster in turn through Helios, so the cluster names must match clusters connected to Helios.

## Download
    curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/PowerShell/importExport/exportConfigurationV2_helios.ps1
    curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/powershell/cohesity-api/cohesity-api.ps1
