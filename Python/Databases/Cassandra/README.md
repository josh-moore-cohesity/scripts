# Cassandra Protection Group Duration and GB Read Charts

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`cassandra_pg_duration_charts.py` graphs the run duration trend of every active Cassandra protection group on one or more clusters. For each cluster the script connects through Helios (or MCM) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, lists the Cassandra protection jobs (`protectionJobs?environments=kCassandra`), reads each job's completed regular runs for the last N days (`protectionRuns`), and plots duration and data read per run with Plotly. One HTML file is written per cluster, containing one chart per protection group.

Each chart has two lines against a shared date axis:

* Duration (minutes), purple, left axis
* GB Read (data read from the source), orange, right axis

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pandas`](https://pypi.org/project/pandas/) and [`plotly`](https://pypi.org/project/plotly/) (`pip install pandas plotly`)
* `pyhesity.py` in the same directory as `cassandra_pg_duration_charts.py`
* A Helios (or MCM) connection, because each cluster is selected with `heliosCluster()`

## Components

* `cassandra_pg_duration_charts.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Chart one or more clusters

Chart the last 30 days (the default) for a single cluster:

```
python cassandra_pg_duration_charts.py -v helios.cohesity.com -i -c mycluster1
```

Chart several clusters:

```
python cassandra_pg_duration_charts.py -v helios.cohesity.com -i -c mycluster1 mycluster2
```

Read the cluster names from a text file (one per line):

```
python cassandra_pg_duration_charts.py -v helios.cohesity.com -i -cl clusterlist.txt
```

### Chart specific protection groups

Chart only the named protection groups:

```
python cassandra_pg_duration_charts.py -v helios.cohesity.com -i -c mycluster1 -j dse-pg1 dse-pg2
python cassandra_pg_duration_charts.py -v helios.cohesity.com -i -c mycluster1 -jl pglist.txt
```

### Change the look-back period

Chart the last 7 days:

```
python cassandra_pg_duration_charts.py -v helios.cohesity.com -i -c mycluster1 -daysback 7
```

### Output

For each cluster a file named `<clustername>-dse-job_duration_trends.html` is written to the current directory. Open it in a browser to see one chart per Cassandra protection group. The chart title is the protection group name, the number of days charted and the IDs of the protected sources. While running, the script also prints the average run time and run count for each protection group.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code for authentication |
| -e, --emailmfacode | Send the MFA code by email |

### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names to chart (space separated). Either -c or -cl is required |
| -cl, --clusters | Text file of cluster names, one per line. Either -c or -cl is required |

### Chart Options

| Flag | Description |
| --- | --- |
| -j, --jobname | One or more protection group names to chart (space separated). Optional; default is all Cassandra protection groups |
| -jl, --joblist | Text file of protection group names, one per line. Optional |
| -daysback, --daysback | Number of days of run history to chart (default is 30) |

## Notes

* At least one cluster must be given with `-c` or `-cl`. The script exits with `no clusters specified` otherwise.
* By default the script charts every active, non-deleted Cassandra protection group on each cluster. Use `-j` / `-jl` to chart only the named protection groups (names are matched case-insensitively and must match the full protection group name).
* Only completed regular runs (not currently running) with a recorded `totalBytesReadFromSource` value are charted. A protection group with no such runs in the period is skipped. At most 1000 runs per group are requested.
* Duration is rounded to whole minutes and GB Read is rounded to whole GiB (bytes divided by 1024 three times).
* If a cluster has no Cassandra protection groups, a message is printed and an HTML file with only the heading is still written for that cluster.
* Each chart is written with Plotly's default `to_html` settings, so the Plotly JavaScript library is embedded in the page. The HTML files can therefore be several MB each, but they open without internet access. This was not measured.
* Existing output files for the same cluster are overwritten.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Databases/Cassandra/cassandra_pg_duration_charts.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
