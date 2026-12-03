# Audit Helios API Key Creation and Deletion Using PowerShell

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`Audit_API_Keys.ps1` lists the API keys that have been created or deleted in Helios. It queries the Helios audit log (the `audit-logs` endpoint of the Helios v2 API, filtered on the search string "api key" and the `create` and `delete` actions, up to 5000 records), prints each record to the screen and writes the same records to a CSV file.

## Requirements

* Windows PowerShell 5.1+ or PowerShell 7+ (`pwsh`)
* [`cohesity-api.ps1`](https://github.com/bseltz-cohesity/scripts/tree/master/powershell/cohesity-api) in the same directory as `Audit_API_Keys.ps1`
* A Helios API key

## Components

* `Audit_API_Keys.ps1` - the main script
* `cohesity-api.ps1` - the Cohesity REST API helper module

## Usage

### Report API key activity

```
.\Audit_API_Keys.ps1
```

The script takes no parameters. It authenticates with an API key (`apiauth -apiKeyAuthentication 1`), so you are prompted for the key the first time if one is not already stored by `cohesity-api.ps1`.

## Output

The report is written to `apikey_audit.csv` in the same folder as the script. An existing file with that name is overwritten. The columns are:

`Username,Action,Name,Type,Date`

## Notes

* There are no command-line parameters; the script connects to Helios using the default connection settings of `cohesity-api.ps1`.
* Only the 5000 most recent matching audit log records are requested, so older activity may not appear.
* Values are written without CSV quoting, so a value that contains a comma will shift the columns.
* The output file is always written to the script folder, regardless of the current directory.

## Download
    curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/PowerShell/API%20Key%20Audit/Audit_API_Keys.ps1
    curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/powershell/cohesity-api/cohesity-api.ps1
