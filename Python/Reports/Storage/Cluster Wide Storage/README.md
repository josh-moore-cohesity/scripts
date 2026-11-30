# Cluster Wide Storage Report and Scheduler Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

This folder contains two scripts for the cluster's local **Cluster Wide Storage** report (the report under Reports in the cluster UI, not a Helios report):

* `cluster_wide_storage_report.py` runs the report for one or more clusters and writes an HTML report styled like the cluster UI. The HTML can optionally be emailed as the body of the message.
* `schedule_cluster_wide_storage_report.py` creates, updates or deletes an email schedule for a report on the cluster itself, using the cluster's local scheduler API. The cluster sends the email using its own SMTP settings, so this works on clusters that are not connected to Helios.

The report script calls `GET /irisservices/api/v1/reports/cluster/storage?startTimeMsecs=...&endTimeMsecs=...`. The scheduler script calls `/irisservices/api/v1/public/scheduler` ([API reference](https://developers.cohesity.com/v1-cluster-7.5/reference/createschedulerjob)).

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as the scripts
* [`matplotlib`](https://pypi.org/project/matplotlib/) (`pip install matplotlib`) for the chart in `cluster_wide_storage_report.py`. This is optional: without it the report is still generated, just without the chart.

## Components

* `cluster_wide_storage_report.py` - runs the report and builds the HTML (and optional CSV) output, with optional email
* `schedule_cluster_wide_storage_report.py` - manages the cluster's scheduled email for a report
* `pyhesity.py` - the Cohesity REST API helper module

## Running the Report

### Direct to a Cluster

```
python cluster_wide_storage_report.py -v mycluster -u myuser -d mydomain.net -starttime 2026-11-23 -endtime 2026-11-30
```

### Through Helios

All clusters connected to Helios:

```
python cluster_wide_storage_report.py -i -starttime 2026-11-23 -endtime 2026-11-30
```

Specific clusters:

```
python cluster_wide_storage_report.py -i -c cluster1 cluster2 -starttime 2026-11-23 -endtime 2026-11-30
```

### Email the Report

The HTML report is sent as the body of the email, with the chart as an inline image:

```
python cluster_wide_storage_report.py -v mycluster -u myuser -s smtp.mydomain.net -f reports@mydomain.net -t you@mydomain.net -t team@mydomain.net
```

### Parameters

#### Authentication

| Flag | Description |
|---|---|
| `-v`, `--vip` | Cluster to connect to (default: `helios.cohesity.com`) |
| `-u`, `--username` | Username (default: `helios`) |
| `-d`, `--domain` | Domain (default: `local`) |
| `-i`, `--useApiKey` | Use an API key for authentication |
| `-pwd`, `--password` | Password (optional, otherwise you will be prompted) |
| `-np`, `--noprompt` | Do not prompt for a password |
| `-mcm`, `--mcm` | Connect through Helios/MCM |
| `-m`, `--mfacode` | MFA code |
| `-e`, `--emailmfacode` | Send the MFA code by email |
| `-c`, `--clustername` | Helios cluster(s) to report on (optional, default is all connected clusters) |
| `-cl`, `--clusters` | Text file of cluster names, one per line (optional) |

#### Report Options

| Flag | Description |
|---|---|
| `-starttime`, `--starttime` | Start of the report range (optional, default is 7 days before the end time). Formats: `YYYY-MM-DD`, `YYYY-MM-DD HH:MM`, `MM/DD/YYYY`, `MM/DD/YYYY HH:MM` (local time) |
| `-endtime`, `--endtime` | End of the report range (optional, default is now). A date with no time means the end of that day |
| `-outputpath`, `--outputpath` | Folder for the output files (default: `./Results`) |
| `-csv`, `--csv` | Also write summary and daily CSV files |

#### Email Options

Sending requires `-s`, `-f` and at least one `-t`.

| Flag | Description |
|---|---|
| `-s`, `--smtpserver` | SMTP server |
| `-sp`, `--smtpport` | SMTP port (default: 25) |
| `-f`, `--sendfrom` | Sender email address |
| `-t`, `--sendto` | Recipient. Repeat the flag or use commas for several |
| `-tls`, `--starttls` | Use STARTTLS |
| `-su`, `--smtpuser` | SMTP username (optional) |
| `-spw`, `--smtppassword` | SMTP password (optional) |

### Output

* `cluster_wide_storage_report-<date>.html` - one section per cluster showing capacity (raw / minimum usable), storage used, storage reduction, daily growth rate, utilization ratio, date to exceed 80% utilization, a storage used chart, and a daily table
* `cluster_wide_storage_report_summary-<date>.csv` and `cluster_wide_storage_report_daily-<date>.csv` - only with `-csv`

## Scheduling the Report on the Cluster

The scheduler script creates a schedule on the cluster that emails a report. If a schedule with the same name (`-sn`) already exists, it is updated instead of duplicated.

Preview the request without sending it:

```
python schedule_cluster_wide_storage_report.py -v mycluster -u myuser -sn "Cluster Wide Storage" -rt <reportType> -rr you@mydomain.net -dow 1 -hr 9 -dryrun
```

Create or update a weekly schedule (Mondays at 9am):

```
python schedule_cluster_wide_storage_report.py -v mycluster -u myuser -sn "Cluster Wide Storage" -rt <reportType> -rr you@mydomain.net -rr team@mydomain.net -dow 1 -hr 9 -ld 7 -es "Weekly Cluster Wide Storage"
```

Send once instead of recurring:

```
python schedule_cluster_wide_storage_report.py -v mycluster -u myuser -sn "CWS Test" -rt <reportType> -rr you@mydomain.net -once
```

Delete a schedule:

```
python schedule_cluster_wide_storage_report.py -v mycluster -u myuser -sn "Cluster Wide Storage" -delete
```

### Scheduler Parameters

Authentication parameters (`-v`, `-u`, `-d`, `-i`, `-pwd`, `-np`, `-mcm`, `-m`, `-e`, `-c`, `-cl`) are the same as above.

| Flag | Description |
|---|---|
| `-sn`, `--schedulename` | Name of the schedule (required). Also used to find an existing schedule |
| `-rt`, `--reporttype` | Report type string for Cluster Wide Storage (required unless deleting). See Notes |
| `-rr`, `--recipient` | Recipient email address (required unless deleting). Repeat the flag or use commas for several |
| `-es`, `--emailsubject` | Email subject line (optional) |
| `-dow`, `--daysofweek` | Day(s) of the week to send, 0-6 (default: `1`) |
| `-hr`, `--hour` | Hour of the day to send, 0-23 (default: `9`) |
| `-tz`, `--timezone` | Timezone (default: `America/New_York`) |
| `-ld`, `--lastndays` | Number of days of data in the report (default: `7`) |
| `-of`, `--outputformat` | Output format (default: `html`) |
| `-once`, `--sendonce` | Send one report instead of a recurring schedule |
| `-dryrun`, `--dryrun` | Show what would be sent or deleted without changing anything |
| `-delete`, `--delete` | Delete the named schedule |

## Notes

* **The Cluster Wide Storage report type is not built in to `schedule_cluster_wide_storage_report.py`.** The cluster's scheduler API takes a report type string (for example `kBackupSummaryReport` for the Backup Summary report), and the published API reference does not list the value for Cluster Wide Storage. To find it, open the Cluster Wide Storage page in the cluster UI, use the email/schedule button with your browser's DevTools Network tab open, and read the `type` in the request payload. Pass that value with `-rt`. The request body the script builds has been checked with `-dryrun` only; a real create, update or delete has not been tested against Cluster Wide Storage.
* `-dow` is the day of the week as a number from 0 to 6. The API reference does not say whether 0 is Sunday or Monday, so confirm with the first email received.
* The `parameters` sent for the report (`lastNDays` and `timezone`) are based on the Backup Summary report. Compare against what the UI sends for Cluster Wide Storage if the report does not look right.
* Emails from the cluster scheduler use the cluster's report layout and its SMTP settings. For the dark, UI-styled report as an email body, run `cluster_wide_storage_report.py` with the email options instead (for example from Windows Task Scheduler or cron).
* In `cluster_wide_storage_report.py`, the daily values are one per day and the last value is the end date of the range.
* The "Date to Exceed 80% Utilization" can be a date centuries away on a lightly used cluster. That is the value the cluster returns.

## Download

Run these commands from PowerShell or a terminal to download the scripts:

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/main/Python/Reports/Storage/Cluster%20Wide%20Storage/cluster_wide_storage_report.py
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/main/Python/Reports/Storage/Cluster%20Wide%20Storage/schedule_cluster_wide_storage_report.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
