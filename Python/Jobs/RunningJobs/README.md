# Show Running Protection Jobs and Their Progress

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`running_jobs.py` lists the protection groups that are currently running on one or more clusters, with the run type, how long each run has been going and its percent complete. With `-s` it also reports the progress of each object (server, VM and so on) in the run that has not finished yet. The script connects through Helios (or directly to a cluster) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper. It finds running groups with the v2 `data-protect/protection-groups` API (`lastRunLocalBackupStatus=Running`), then reads each group's running runs and the per-object progress monitors.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `running_jobs.py`

## Components

* `running_jobs.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Show Running Jobs

Connect to Helios and check one cluster (the cluster name is required, see Notes):

```
python running_jobs.py -i -c mycluster
```

Check several clusters, or a list of clusters (one per line):

```
python running_jobs.py -i -c mycluster1 -c mycluster2
python running_jobs.py -i -cl clusters.txt
```

## Show Progress of Each Object

Add `-s` to print the progress of each unfinished object and to write the results to the CSV file:

```
python running_jobs.py -i -c mycluster -s
python running_jobs.py -i -cl clusters.txt -s
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -p, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code. Accepted, but not passed to the login by this script |
| -e, --emailmfacode | Send the MFA code by email. Accepted, but not passed to the login by this script |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | Cluster to check (repeat the flag for more than one) |
| -cl, --clusters | Text file of clusters to check (one per line). At least one of -c or -cl is required |

### Output

| Flag | Description |
| --- | --- |
| -s, --showobjects | Show the progress of each object that is not yet complete, and write those rows to the CSV file |
| -j, --jobname | Accepted, but has no effect in this version of the script |
| -n, --numruns | Accepted, but has no effect in this version of the script (default is 10) |

## Output

The screen shows, for each running protection group, the number of runs in progress, the run type and run time, and the percent complete (the average of the objects' progress). With `-s` it prints one line per unfinished object instead.

A CSV file `runningjobs-<date>.csv` (`<date>` is `YYYY-MM-DD`) is written to the current directory with the columns `Cluster Name, Job Name, Run Type, Start Time, Run Time, % Complete, Object`. Rows are only written when `-s` is used, one per unfinished object; without `-s` the file contains only the header row. A second run on the same day overwrites the file.

## Notes

* At least one cluster must be given with `-c` or `-cl`, even when connecting directly to a cluster. When connecting directly (`-v` is a cluster, not Helios), the cluster names are not used to select a cluster: the connected cluster is queried once for each name given, so give a single name.
* `-m`, `-e`, `-j` and `-n` are present in the argument list but are not used, so MFA codes cannot be supplied to this script, and the output is not limited to particular jobs or a number of runs.
* Errors while reading the progress of a run are silently skipped, so a run may show no progress lines.
* Only protection groups whose last run has a local backup status of `Running` are considered, and within them only runs with a running backup status are reported.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/RunningJobs/running_jobs.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
