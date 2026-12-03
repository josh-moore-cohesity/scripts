# Report Threat Scan Results Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`threat_scan_report.py` reports on Cohesity threat scans (IOC scans) run in a selected time window. It connects to Helios, finds the threat scans and their runs, and writes two CSV files: a summary with one row per completed scan run, and a detail file listing the affected files found. The script is read only and does not change anything on Helios or the clusters.

It uses the Helios endpoints `argus/api/v1/public/ioc/scans`, `.../scans/<id>/runs` and `.../runs/<id>/affected-files`, plus `cluster-mgmt/info` to resolve cluster names, using the [pyhesity](https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py) REST API wrapper.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `threat_scan_report.py`
* A Helios user or API key with permission to view threat scans

## Components

* `threat_scan_report.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Last 30 Days (Default)

With no date options the script reports on scans from the last 30 days:

```
python threat_scan_report.py -i
```

### Scans Newer Than N Days

Report on scan activity from the last 90 days:

```
python threat_scan_report.py -i -nt 90
```

### Scans Within a Date Window

Report on scan activity from 90 days ago up to 30 days ago:

```
python threat_scan_report.py -i -nt 90 -ot 30
```

### Unattended Run

```
python threat_scan_report.py -i -np
```

## Output

Two files are written to the current directory, and the script prints each scan name as it is processed. Values are not quoted.

### Summary File

`threat_scans_summary-<yyyy-mm-dd>.csv` has one row per completed scan run (runs that have not ended are skipped):

| Column | Description |
| --- | --- |
| Scan Name | Name of the threat scan |
| Start Time | Run start time (`yyyy-mm-dd hh:mm`, local time) |
| End Time | Run end time (`yyyy-mm-dd hh:mm`, local time) |
| Duration | Run duration as `days:hh:mm:ss` |
| Cluster | Cluster name of the first object in the run |
| Scanned | Number of objects scanned |
| Total | Total number of objects in the run |
| Scan Method | Scan method of the first object in the run |
| OS | Always empty, a placeholder to fill in manually |
| ScanId | Scan ID |
| RunId | Run ID |
| Threat Feed | `Default` if the scan uses the built-in threats, otherwise `Non Default` |
| Threats | Number of affected snapshots in the run |
| Unique Files | Number of affected files in the run |
| Error | Health message of the run (`None` if there is no message) |

### Detail File

`threat_scans-details-<yyyy-mm-dd>.csv` lists the affected files for each run:

| Column | Description |
| --- | --- |
| Scan Name | Name of the threat scan |
| Start Time | Run start time |
| Object | Name of the object the file was found on |
| File Path | Path of the affected file |
| File Hash | Hash of the affected file |
| Snapshot Date | Date and time of the snapshot that contains the file |
| Threat Family | Threat family |
| Threat Category | Threat category |
| Severity | Severity |

If the affected files cannot be retrieved for a run, one row per scanned object is written instead, with the text `No Files Found` (only the scan name, start time and object name are filled in).

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | (optional) Helios endpoint (default `helios.cohesity.com`) |
| -u, --username | (optional) Username (default `helios`) |
| -d, --domain | (optional) Domain (default `local`) |
| -mcm, --mcm | (optional) Passed to pyhesity as the Helios/MCM connection option |
| -i, --useApiKey | (optional) Use an API key for authentication |
| -pwd, --password | (optional) Password or API key (will be prompted for, or read from the stored password, if omitted) |
| -np, --noprompt | (optional) Do not prompt for a password (use for scheduled runs) |
| -m, --mfacode | (optional) MFA code (see Notes) |
| -e, --emailmfacode | (optional) Send the MFA code by email (see Notes) |

### Date Range

| Flag | Description |
| --- | --- |
| -nt, --newerthan | (optional) Start of the window, in days ago (default `30`) |
| -ot, --olderthan | (optional) End of the window, in days ago (default `0`, meaning now) |

## Notes

* **The default is the last 30 days, not all scans.** Use a larger `-nt` value to go further back.
* Only the first 10 affected files are retrieved for each scan run (`pageSize=10`), so the detail file is a sample for runs with many affected files. Use the `Threats` and `Unique Files` columns in the summary file for the full counts.
* The cluster name and scan method are taken from the first object in each run. A run that covers objects on several clusters is reported against the cluster of the first object only.
* The `OS` column is intentionally left blank.
* The files are written to the current directory, and file paths containing commas are not quoted, so those rows can split across columns when opened in a spreadsheet.
* The script does not page through the scan list (the runs request uses a page size of 100), so very large environments may return incomplete results.
* `-m` and `-e` (email MFA code) are accepted on the command line but the script does not pass them to the authentication call, so MFA codes are not used. Use an API key (`-i`) or the interactive prompt instead. Note that `-e` here is the email MFA option (it is not an entity filter).
* The detail file header contains a leading space in ` File Hash`, and the summary file headers contain leading spaces in ` Duration` and ` Threats`.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Security/Threat%20Scans/threat_scan_report.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
