# Query, Set and Clear Cohesity Gflags and Feature Flags

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

This folder contains two scripts that use the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper:

* `gflags.py` queries, sets or clears gflags (per service configuration flags) on one, several, or all clusters connected to Helios, can import a list of gflags from a file, and can ask the cluster to restart the affected services. It uses `/clusters/gflag` and `/nexus/cluster/restart`.
* `featureflags.py` queries, sets or clears feature flags on a single cluster, or imports them from a file. It uses `clusters/feature-flag` (API v2).

Both scripts always finish by listing the current flags and saving them to a CSV file.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as the scripts
* `-c all` in `gflags.py` requires a Helios connection

## Components

* `gflags.py` - query, set, clear and import gflags (multi-cluster)
* `featureflags.py` - query, set, clear and import feature flags (single cluster)
* `pyhesity.py` - the Cohesity REST API helper module

## gflags.py

### Query Gflags

Query one cluster, several clusters, a cluster list file, or every cluster connected to Helios:

```
python gflags.py -k -c mycluster1
python gflags.py -k -c mycluster1 mycluster2
python gflags.py -k -cl clusters.txt
python gflags.py -k -c all
```

Flags whose reason starts with `Auto` or `Maybe` are not listed.

### Set a Gflag

`-s`, `-n`, `-f` and `-r` are all required. Add `-e` to make the flag effective now (otherwise it is saved with `effectiveNow` false):

```
python gflags.py -k -c mycluster1 -s kMagneto -n my_flag_name -f 1 -r "Reason for change" -e
```

Set the flag and restart the affected service afterwards:

```
python gflags.py -k -c mycluster1 -s kMagneto -n my_flag_name -f 1 -r "Reason for change" -e -x
```

### Clear a Gflag

`-s`, `-n` and `-r` are required:

```
python gflags.py -k -c mycluster1 -s kMagneto -n my_flag_name -r "Reason for change" -clear
```

### Import Gflags from a File

Apply every flag in a file to one or more clusters:

```
python gflags.py -k -cl clusters.txt -i importgflags.txt -e
```

The import file has one flag per line (no header row), in the format `service name,flag name,flag value,reason`. Commas inside a flag value must be written as `;;`. The reason may contain commas. For example:

```
kMagneto,my_flag_name,1,Reason for change
kBridge,another_flag,a;;b;;c,Reason for second change
```

### Output

* `gflags-<cluster>.csv` for each cluster named with `-c` or `-cl`
* `all-cluster-gflags-<date>.csv` when `-c all` is used (date is `YYYY-MM-DD`)

Columns: `Cluster, Service Name, Flag Name, Flag Value, Reason`. Commas in flag values are written as `;;`, so a file saved by the script uses the same convention as the import file. With `-c all`, clusters that are not connected to Helios are listed as `<cluster>,Disconnected From Helios`.

### gflags.py Parameters

#### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint, MCM or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -k, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code for authentication |
| -em, --emailmfacode | Send the MFA code by email |

#### Cluster Selection

At least one cluster must be given with `-c` or `-cl`, otherwise the script prints `no clusters specified` and exits.

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names, separated by spaces, or `all` for every cluster connected to Helios. Required unless -cl is used |
| -cl, --clusters | Text file of cluster names (one per line). Required unless -c is used |

#### Gflag Changes

If neither `-f`, `-clear` nor `-i` is used, the script only queries.

| Flag | Description |
| --- | --- |
| -s, --servicename | Service name, for example kMagneto. Required to set or clear a gflag |
| -n, --flagname | Gflag name. Required to set or clear a gflag |
| -f, --flagvalue | Gflag value. Setting a gflag requires -f |
| -r, --reason | Reason for the change. Required to set or clear a gflag |
| -e, --effectivenow | Make the change effective immediately |
| -clear, --clear | Clear the gflag instead of setting it (-f is not needed) |
| -i, --importfile | Text file of flags to set (`service name,flag name,flag value,reason`, one per line) |
| -x, --restartservices | Restart the services that were changed |

## featureflags.py

### Query Feature Flags

```
python featureflags.py -k -c mycluster1
```

### Set a Feature Flag

`-n` and `-r` are required. Add `-ui` to mark the flag as a UI feature:

```
python featureflags.py -k -c mycluster1 -n my_feature_flag -r "Reason for change"
python featureflags.py -k -c mycluster1 -n my_feature_flag -r "Reason for change" -ui
```

The flag is always saved as approved.

### Clear a Feature Flag

`-r` is not required when clearing:

```
python featureflags.py -k -c mycluster1 -n my_feature_flag -x
```

### Import Feature Flags from a File

```
python featureflags.py -k -c mycluster1 -i featureFlags-mycluster1.csv
```

The first line of the import file is treated as a header and skipped. Each following line is `flag name,is UI feature,is approved,reason`, so a file previously saved by the script can be imported directly. A UI feature value of `FALSE` (any case) sets the flag as non-UI, anything else sets it as a UI feature. The `is approved` column is ignored, and the reason is read up to the first comma.

### Output

`featureFlags-<cluster name>.csv` in the current directory, listing the flags after any change, with the columns `Flag Name, is UI Feature, is Approved, Reason, Timestamp`.

### featureflags.py Parameters

#### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint, MCM or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -t, --tenant | Tenant ID to act as (optional) |
| -k, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mcm, --mcm | Connect through MCM |
| -m, --mfacode | MFA code for authentication |

#### Cluster Selection

| Flag | Description |
| --- | --- |
| -c, --clustername | Single cluster name. Required when connecting to Helios or MCM |

#### Feature Flag Changes

If neither `-n` nor `-i` is used, the script only queries. If both are given, `-n` is used and `-i` is ignored.

| Flag | Description |
| --- | --- |
| -n, --flagname | Feature flag name to set or clear |
| -r, --reason | Reason for the change. Required when setting a flag |
| -ui, --isuifeature | Mark the flag as a UI feature (default is not a UI feature) |
| -x, --clear | Clear the flag instead of setting it |
| -i, --importfile | CSV file of flags to set (see above) |

## Notes

* Only gflags whose reason does not start with `Auto` or `Maybe` are listed and saved to the CSV.
* In `gflags.py` the single letter `-e` means "effective now"; the email MFA code flag is `-em`. In `featureflags.py` there is no email MFA flag, and the clear flag is `-x` (in `gflags.py`, `-x` restarts services and the clear flag is `-clear`).
* In `gflags.py`, `-clear` only applies to the single flag given with `-s`/`-n`/`-r`. It is ignored when `-i` is used, so imported flags are always set.
* `-x` in `gflags.py` restarts the services of the flags that were set or cleared by that run (the service name without its leading `k`, lowercased), using the cluster ID of each cluster. Flags imported for the `nexus` service are not restarted; the script prints `Cant restart services: nexus` instead.
* If a cluster cannot be selected through Helios, `gflags.py` adds a `<cluster>,Disconnected From Helios` row to the output, and skips that cluster. If a cluster does not return its info or its gflags, a `<cluster>,Server API Error` row is added instead.
* When several clusters are given to `gflags.py` (not `-c all`), a `gflags-<cluster>.csv` file is created for each, but the rows for all of the clusters are written only to the file of the last cluster in the list; the other files contain just the header line. Use `-c all`, or run the script once per cluster, to keep results separate.
* The cluster list is required by `gflags.py` even when connecting directly to a cluster with `-v`. In that case no cluster is selected and the script repeats the same operation once per name listed, so give a single name.
* `gflags.py` pauses one second after each flag change.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Gflags/gflags.py
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Gflags/featureflags.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
