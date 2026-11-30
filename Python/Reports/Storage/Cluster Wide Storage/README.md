# Cluster Wide Storage Report Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`cluster_wide_storage_report.py` runs the cluster's local **Cluster Wide Storage** report (the report under Reports in the cluster UI, not a Helios report) for one or more clusters and writes an HTML report styled like the cluster UI. The HTML can optionally be emailed as the body of the message.

The script calls `GET /irisservices/api/v1/reports/cluster/storage?startTimeMsecs=...&endTimeMsecs=...`.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `cluster_wide_storage_report.py`
* [`matplotlib`](https://pypi.org/project/matplotlib/) (`pip install matplotlib`) for the chart. This is optional: without it the report is still generated, just without the chart.

## Components

* `cluster_wide_storage_report.py` - runs the report and builds the HTML (and optional CSV) output, with optional email
* `pyhesity.py` - the Cohesity REST API helper module

## Running the Report

### Direct to a Cluster

Last 7 days (the range is calculated for you):

```
python cluster_wide_storage_report.py -v mycluster -u myuser -d mydomain.net -db 7
```

Specific start and end dates:

```
python cluster_wide_storage_report.py -v mycluster -u myuser -d mydomain.net -starttime 2026-11-23 -endtime 2026-11-30
```

### Through Helios

All clusters connected to Helios:

```
python cluster_wide_storage_report.py -i -db 7
```

Specific clusters:

```
python cluster_wide_storage_report.py -i -c cluster1 cluster2 -db 7
```

### Open the Report in a Browser

Add `-s` to open the finished HTML report in your default web browser:

```
python cluster_wide_storage_report.py -v mycluster -u myuser -db 7 -s
```

### Email the Report

The HTML report is sent as the body of the email, with the chart as an inline image:

```
python cluster_wide_storage_report.py -v mycluster -u myuser -db 7 -smtp smtp.mydomain.net -f reports@mydomain.net -t you@mydomain.net -t team@mydomain.net
```

To send it on a schedule, run the script from Windows Task Scheduler or cron.

## Parameters

### Authentication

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
| `-c`, `--clustername` | Helios cluster(s) to report on (optional, default is all connected clusters). `-c all` also means all connected clusters |
| `-cl`, `--clusters` | Text file of cluster names, one per line (optional) |

### Report Options

| Flag | Description |
|---|---|
| `-db`, `--dayback` | Number of days back to report on (optional). The start is midnight that many days ago and the end is the end of today, so `-db 7` gives the same 7-day range as the cluster UI. When specified, `-starttime` and `-endtime` are ignored |
| `-starttime`, `--starttime` | Start of the report range (optional, default is 7 days before the end time). Formats: `YYYY-MM-DD`, `YYYY-MM-DD HH:MM`, `MM/DD/YYYY`, `MM/DD/YYYY HH:MM` (local time) |
| `-endtime`, `--endtime` | End of the report range (optional, default is now). A date with no time means the end of that day |
| `-outputpath`, `--outputpath` | Folder for the output files (default: `./Results`) |
| `-csv`, `--csv` | Also write a CSV file. With more than one cluster it has one row per cluster (most recent consumption); with a single cluster it has one row per day for the range |
| `-s`, `--show` | Open the HTML report in the default web browser when finished |

### Email Options

Sending requires `-smtp`, `-f` and at least one `-t`.

| Flag | Description |
|---|---|
| `-smtp`, `--smtpserver` | SMTP server |
| `-sp`, `--smtpport` | SMTP port (default: 25) |
| `-f`, `--sendfrom` | Sender email address |
| `-t`, `--sendto` | Recipient. Repeat the flag or use commas for several |
| `-tls`, `--starttls` | Use STARTTLS |
| `-su`, `--smtpuser` | SMTP username (optional) |
| `-spw`, `--smtppassword` | SMTP password (optional) |

## Output

* `cluster_wide_storage_report-<date>.html` - one section per cluster showing capacity (raw / minimum usable), storage used, storage reduction, daily growth rate, utilization ratio, date to exceed 80% utilization, a storage used chart, and a daily table
* `cluster_wide_storage_report-<date>.csv` - only with `-csv`. The format depends on how many clusters were reported on:
  * More than one cluster: one row per cluster with the most recent values - capacity (raw / minimum usable, TiB), used %, average daily growth (GiB), date to exceed 80% utilization, and the latest logical usage (GiB), physical usage (GiB) and data reduction ratio
  * One cluster: one row per day for the whole range with logical usage (GiB), physical usage (GiB) and data reduction ratio

## Notes

* The daily values are one per day, and the last value is the end date of the range.
* The "Date to Exceed 80% Utilization" can be a date centuries away on a lightly used cluster. That is the value the cluster returns.
* Without `matplotlib`, the report is generated without the chart and a notice is printed.
* In the emailed version the chart is sent as an inline image, so it displays in clients that block embedded data images. Outlook dark mode may shift colors slightly.

## Download

Run these commands from PowerShell or a terminal to download the script:

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/main/Python/Reports/Storage/Cluster%20Wide%20Storage/cluster_wide_storage_report.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
