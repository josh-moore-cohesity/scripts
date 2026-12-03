# Cassandra Protection Group Backup Performance Monitor

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`performance_monitor_cassandra.py` monitors the throughput of an actively running Cassandra protection group backup. Using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, it finds the protection group by name, finds its currently running run, and reads the run's progress events (`data-protect/runs/<id>/progress`) to learn which Cohesity view the backup is writing to (the "Backup will write to view" event). It then repeatedly samples that view's write statistics from the cluster's local stats page (`http://127.0.0.1:11111/`, through `allssh.sh links`) for the requested time, prints the results to the screen and saves them to a file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `performance_monitor_cassandra.py`
* The script must be run on a Cohesity cluster node (or a host where `allssh.sh` and the cluster's `127.0.0.1:11111` stats page are available), because the statistics are collected by running a local shell command
* A connection to the cluster itself (use the cluster VIP with `-v`). The script does not select a cluster through Helios

## Components

* `performance_monitor_cassandra.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Monitor a running backup with default settings

Monitor protection group `dse-pg1` for 5 minutes, sampling every 10 seconds:

```
python performance_monitor_cassandra.py -v cluster1.mydomain.com -u admin -pg dse-pg1
```

### Monitor for a longer time at a different sampling interval

Monitor for 20 minutes, sampling every 30 seconds:

```
python performance_monitor_cassandra.py -v cluster1.mydomain.com -u admin -pg dse-pg1 -runtime 20 -interval 30
```

### Output

Each sample is printed to the screen. When monitoring finishes, all samples are written to `cassandra-pg-performance-<protection group name>-<date>.csv` in the current directory. The file contains the raw lines returned by the stats page for the view's `Backup` entries (lines that mention `MiBps` or `KiBps`) rather than comma-separated columns. The script also prints the protection group ID, the active run ID, the run task path and the view name that it found.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the cluster (default is helios.cohesity.com, which is not suitable for this script, see Notes) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM (not recommended for this script, see Notes) |
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |

### Monitoring Options

| Flag | Description |
| --- | --- |
| -pg, --protectiongroup | Name of the Cassandra protection group to monitor (required) |
| -runtime, --runtime | Duration to run the monitor, in minutes (default is 5) |
| -interval, --interval | Number of seconds to wait between samples (default is 10) |

## Notes

* The protection group must have a run in the `Running` state when the script starts. If no run is active, the script prints `No Active Run Found for PG <name>` and exits.
* The script exits with an error if the protection group name is not found, if the progress events do not contain a `Backup will write to view` message, or if the view cannot be found.
* The script has no cluster selection (no `-c` parameter, and `heliosCluster()` is never called), so the default of `helios.cohesity.com` will not work. Connect to the cluster VIP or a node.
* The samples are held in memory and written to the file only after the monitor time has elapsed. If you interrupt the script early, nothing is saved.
* The command that collects the statistics uses `allssh.sh` and `links` to read the cluster's internal stats page, filtered to the "View Stats Averaged over 60 secs" section. It is an internal interface and its output format may change between Cohesity versions.
* Only the first object of the active run is used when reading the progress events.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/Performance%20Monitoring/performance_monitor_cassandra.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
