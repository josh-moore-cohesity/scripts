# Close Anti-Ransomware Anomaly Alerts Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`close_anomalies.py` finds Anti-Ransomware anomaly incidences across all Helios-connected clusters, filters them by anomaly strength, age and/or entity name, and (optionally) closes them by setting the alert state to `Resolved`. Without `-r` the script is report only: it lists the matching incidences and writes them to a CSV, but changes nothing.

The script reads incidences from the Helios endpoint `argus/api/v1/public/incidences` (shield type `ANTI_RANSOMWARE`, last 365 days) and resolves each one with a `PUT` to `alert-service/alerts/<id>/state` using the [pyhesity](https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py) REST API wrapper.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `close_anomalies.py`
* A Helios user or API key with permission to view and resolve Anti-Ransomware alerts

## Components

* `close_anomalies.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

At least one of `-s` (strength) or `-o` (older than) must be specified. Both can be used together, and `-e` (entity) can be added to narrow the results further. `-e` on its own is not enough.

### Report Only (Do Not Close)

Without `-r` the script only reports. List incidences with a strength of 70 or less that are older than 60 days for a specific entity:

```
python close_anomalies.py -i -s 70 -o 60 -e server1
```

### Close by Strength

Close all anomalies with a strength of 70% or less:

```
python close_anomalies.py -i -s 70 -r
```

### Close by Age

Close all anomalies older than 60 days:

```
python close_anomalies.py -i -o 60 -r
```

### Close by Strength and Age

Close anomalies with a strength of 70% or less that are older than 60 days:

```
python close_anomalies.py -i -s 70 -o 60 -r
```

### Close by Strength and Entity

Close anomalies with a strength of 70% or less for a specific entity:

```
python close_anomalies.py -i -s 70 -e server1 -r
```

### Close by Strength, Age and Entity

```
python close_anomalies.py -i -s 70 -o 60 -e server1 -r
```

## Output

Matching incidences are printed to the screen (tab separated) and saved to `anomalies-<yyyy-mm-dd>.csv` in the current directory. The rows are sorted and the values are not quoted.

| Column | Description |
| --- | --- |
| Entity | Entity name (written in lower case) |
| Cluster | Name of the cluster the anomaly was detected on |
| Source | Name of the protection source |
| Date | Date and time of the incidence (local time) |
| Strength | Anomaly strength |
| ID | Incidence (alert) ID that is passed to the resolve call |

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
| -emfa, --emailmfacode | (optional) Send the MFA code by email (see Notes) |

### Filters

| Flag | Description |
| --- | --- |
| -s, --strength | (optional\*) Match anomalies with a strength less than or equal to this value |
| -o, --olderthan | (optional\*) Match anomalies older than this many days |
| -e, --entity | (optional) Match anomalies for this entity name (case-insensitive, exact match) |

\* At least one of `-s` or `-o` is required.

### Action

| Flag | Description |
| --- | --- |
| -r, --resolve | (optional) Close (resolve) the matching anomalies. Without this flag the script only reports |

## Notes

* **Changes are made only with `-r`.** With `-r`, every incidence in the list is set to the alert state `Resolved` through the Helios alert service. There is no confirmation prompt, and the script does not check the result of each resolve call. Run once without `-r` and review the list (and the CSV) first.
* The script always prints "Closing the above N incidences if -r was specified", even when `-r` was not used. Nothing is closed unless `-r` is present.
* Only incidences from the last 365 days are retrieved, and the script uses a single request (it does not page through results), so very large result sets may be truncated by the API.
* `-e` is an exact (not partial) match on the entity name, ignoring case. If no incidence matches the entity the script prints `<entity> not found` and exits.
* `-s` matches strength less than or equal to the value given, and `-o` matches incidences at least that many days old.
* The output file is created as soon as the script starts, before the arguments are validated, so an empty `anomalies-<date>.csv` can be left behind if the script exits early.
* `-m` and `-emfa` are accepted on the command line but the script does not pass them to the authentication call, so MFA codes are not used. Use an API key (`-i`) or the interactive prompt instead.
* If no incidences match the criteria, the script prints `No incidences matched criteria` and exits with code 1.

## See Also

Other scripts in this folder:

* [DataLock](DataLock/README.md) - report policies without datalock configured
* [Quorum](Quorum/README.md) - report Helios quorum group configuration
* [Threat Scans](Threat%20Scans/README.md) - report threat scan results
* [Vaulting](Vaulting/README.md) - pause or resume data isolation vaulting

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Security/close_anomalies.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
