# Custom Reporting Database Helpers (Firewall and Postgres Details)

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

This folder holds two small scripts for working with the Cohesity reporting (Postgres) database on one or more clusters, using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper through Helios:

* `allow_reporting_db_firewall.py` reads each cluster's firewall configuration (`/nexus/firewall/list`) and, where the `Reporting database` profile is not already set to `allow`, changes it to `allow` and saves the change (`PUT /nexus/v1/firewall/update`).
* `get_cohesity_postgres_details.py` reads the Postgres connection details of each cluster (`GET postgres`) and writes them to a CSV file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as the scripts
* A Helios connection if you use `-c all`

## Components

* `allow_reporting_db_firewall.py` - sets the Reporting database firewall profile to allow
* `get_cohesity_postgres_details.py` - exports the Postgres connection details per cluster
* `pyhesity.py` - the Cohesity REST API helper module

## Allow the Reporting Database Firewall

Enable the firewall profile on one cluster:

```
python allow_reporting_db_firewall.py -i -c mycluster1
```

Enable it on several clusters, using a cluster list file (one cluster name per line):

```
python allow_reporting_db_firewall.py -i -cl clusters.txt
```

Enable it on every cluster that is connected to Helios:

```
python allow_reporting_db_firewall.py -i -c all
```

For each cluster the script prints either `Reporting Database firewall already allowed on cluster <cluster>` or `Enabling Reporting Database Firewall (Allow)`. No file is written.

## Get Postgres Details

Get the details for one cluster, several clusters, a cluster list file, or all clusters connected to Helios:

```
python get_cohesity_postgres_details.py -i -c mycluster1
python get_cohesity_postgres_details.py -i -c mycluster1 mycluster2
python get_cohesity_postgres_details.py -i -cl clusters.txt
python get_cohesity_postgres_details.py -i -c all
```

The output is written to `postgres-<date>.csv` (date is `YYYY-MM-DD`) in the current directory, with the columns `Cluster, Node IP, Port, User, Password` (one row per cluster).

## Parameters

Both scripts take the same parameters.

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint, MCM or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -i, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code (accepted, but not passed to the login, see Notes) |
| -e, --emailmfacode | Send the MFA code by email (accepted, but not passed to the login, see Notes) |

### Cluster Selection

At least one cluster must be given with `-c` or `-cl`, otherwise the script prints `no clusters specified` and exits.

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names, separated by spaces, or `all` for every cluster connected to Helios. Required unless -cl is used |
| -cl, --clusters | Text file of cluster names (one per line). Required unless -c is used |

## Notes

* `get_cohesity_postgres_details.py` writes the Postgres default user name and password for each cluster to `postgres-<date>.csv` in clear text. Protect the file and delete it when you are finished with it.
* The output file of `get_cohesity_postgres_details.py` is created (and an existing file for the same date overwritten) before authentication, so a failed run can leave an empty file behind.
* `all` is only recognized as the first cluster name given, and requires a Helios connection.
* The `-m` and `-e` MFA flags are accepted by both scripts but are not passed to the login call, so they have no effect. Use an API key (`-i`).
* `allow_reporting_db_firewall.py` only changes the `Reporting database` profile, and only when its action is not already `allow`. The script does not check the result of the update, and prints nothing if a cluster has no `Reporting database` profile.
* `get_cohesity_postgres_details.py` uses the first Postgres entry returned by each cluster.
* The cluster list is required even when connecting directly to a cluster with `-v`. In that case no cluster is selected and the script simply repeats the same query once per name listed.
* When connecting through Helios or MCM the scripts exit if they cannot select one of the named clusters.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Custom%20Reporting/allow_reporting_db_firewall.py
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Custom%20Reporting/get_cohesity_postgres_details.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
