# Audit Helios API Key Creation and Deletion Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`audit_api_keys.py` reports which API keys were created or deleted in Helios over a recent period. It queries the Helios audit log (the `audit-logs` endpoint of the Helios v2 API) for entity type `ApiKey` and actions `create` and `delete`, prints each event, and saves the events to a CSV file in the current directory. The script only reads the audit log and makes no changes.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pyhesity.py`](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) in the same directory as `audit_api_keys.py`
* A Helios user (or API key) that is allowed to view the audit log

## Components

* `audit_api_keys.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Audit the last 90 days (default)

```
python audit_api_keys.py
```

### Audit a different period

```
python audit_api_keys.py -daysback 30
```

### Authenticate with an API key

```
python audit_api_keys.py -i -daysback 30
```

### What the output looks like

The script first prints the start time it is searching from (in microseconds since the epoch) and the number of events found, then one line per event, and finally the name of the CSV file:

```
1765000000000000
2
user1,create,mykey,ApiKey,2026-11-20 09:15:42
user2,delete,otherkey,ApiKey,2026-11-25 14:02:10

Output saved to apikey_audit-2026-12-03.csv
```

The CSV file `apikey_audit-YYYY-MM-DD.csv` (today's date) is written to the current directory with the columns `Username,Action,Name,Type,Date`.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Cohesity endpoint (optional, default is helios.cohesity.com) |
| -u, --username | Username (optional, default is helios) |
| -d, --domain | Domain of the user (optional, default is local) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -p, --password | Password or API key (optional, will prompt if omitted) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -mcm, --mcm | Connect through MCM (optional) |
| -m, --mfacode | Accepted but not used, see Notes |
| -e, --emailmfacode | Accepted but not used, see Notes |

### Report

| Flag | Description |
| --- | --- |
| -daysback, --daysback | Number of days of audit history to search (optional, default is 90) |

## Notes

* **Helios audit log.** The script reads `audit-logs` from the Helios v2 API, so it needs to authenticate to Helios (the default endpoint). It does not query an individual cluster.
* **MFA flags are not used.** `-m` and `-e` are accepted on the command line but are not passed to the authentication call, so MFA codes are not sent. Use an API key (`-i`) if your Helios user requires MFA.
* **Event limit.** The audit log request asks for at most 10000 events (`count=10000`). A busier environment or a longer `-daysback` could be truncated.
* **Output location.** The CSV file is written to the current working directory and is overwritten if you run the script again on the same day. Values are written as-is without CSV quoting, so a key name containing a comma would shift the columns.
* **Time zone.** Event times in the output and CSV are shown in the local time zone of the machine running the script.
* The first line of console output (the start time in microseconds) is a leftover debug print and can be ignored.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/API%20Key%20Audit/audit_api_keys.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
