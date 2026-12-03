# Auto Protect Unprotected S3 Buckets

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`autoProtectS3.py` finds S3-compatible buckets that are not protected on one or more clusters and adds them to an S3 protection group. For each registered S3 source it refreshes the source, looks for buckets that are not yet protected, skips any that appear in an exclude list, and adds the rest to the existing protection group for that source. Optionally (`-cg`) it creates a new protection group for a source that does not have one yet. A `-preview` mode reports what would be done without changing any protection group. Results are shown on screen and saved to a CSV file. The script connects through Helios (or directly to a cluster) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper and uses the v2 `data-protect/protection-groups` API for the `kS3Compatible` environment.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `autoProtectS3.py`
* An exclude list CSV file (`-xl` is required, see below)

## Components

* `autoProtectS3.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Exclude List

`-xl` is required. It is a CSV file with two columns per line: the S3 source name, then the bucket name. Leave the bucket name empty (`source,`) to exclude every bucket of that source. Blank lines, lines without a comma, and a header row whose first cell is `source`, `sourcename`, `source name` or `source_name` are ignored.

```
s3source1.mydomain.com,bucket1
s3source1.mydomain.com,bucket2
s3source2.mydomain.com,
```

## Preview

Report what would be protected, without changing anything:

```
python autoProtectS3.py -c mycluster -xl exclude_s3.csv -preview
```

## Add Unprotected Buckets to Existing Protection Groups

Run against one cluster, several clusters, or a list of clusters (one per line). When more than one protection group exists for a source, the last one returned by the cluster is used.

```
python autoProtectS3.py -c mycluster -xl exclude_s3.csv
python autoProtectS3.py -c mycluster1 mycluster2 -xl exclude_s3.csv
python autoProtectS3.py -cl clusters.txt -xl exclude_s3.csv
```

Buckets whose source has no protection group are not protected, and are reported with the action `None` unless `-cg` is used.

## Create Protection Groups for Sources That Have None

With `-cg`, a protection group named `<prefix>-<source name>` is created for any source that has no protection group yet, and the unprotected bucket is added to it. Later buckets of the same source are then added to that group. A policy (`-p`) is required to create a group.

```
python autoProtectS3.py -c mycluster -xl exclude_s3.csv -cg -gp S3-PG-ABC -p mypolicy -st 17:00 -tz US/Central
```

Create the new protection groups paused, with an alert email address:

```
python autoProtectS3.py -c mycluster -xl exclude_s3.csv -cg -gp S3-PG-ABC -p mypolicy -pause -ea user1@company.com
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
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
| -c, --clustername | One or more clusters to process (space separated). Used when connecting to Helios |
| -cl, --clusters | Text file of clusters to process (one per line). Used when connecting to Helios |

### Run Options

| Flag | Description |
| --- | --- |
| -xl, --excludelist | CSV file of sources and buckets not to protect. Required |
| -preview, --preview | Report what would be done without updating or creating any protection group |

### New Protection Group Settings (with -cg)

These apply only when a protection group is created.

| Flag | Description |
| --- | --- |
| -cg, --creategroup | Create a protection group for a source that has none |
| -gp, --groupprefix | Protection group name prefix (default is S3-PG-1). The source name is appended, for example `S3-PG-1-s3source1.mydomain.com` |
| -p, --policyname | Protection policy name. Required to create a group |
| -sd, --storagedomain | Storage domain name (default is DefaultStorageDomain) |
| -tz, --timezone | Time zone for the start time (default is US/Eastern) |
| -st, --starttime | Start time in `HH:MM` 24 hour format (default is 05:00) |
| -is, --incrementalsla | Incremental SLA in minutes (default is 1440) |
| -fs, --fullsla | Full SLA in minutes (default is 1440) |
| -pause, --pause | Create the group in a paused state |
| -ea, --emailalerts | Email address to receive failure alerts for the new group (a single address; alerts are on failure only) |

## Output

A CSV file is written to the current directory: `protect-buckets-<date>.csv`, or `protect-buckets-<date>-preview.csv` with `-preview` (`<date>` is `YYYY-MM-DD-HH-MM-SS`). Columns are `Cluster, Source, Bucket, PG, Action, Details`.

| Action | Meaning |
| --- | --- |
| Added | The bucket was added to an existing protection group |
| Created | A new protection group was created for the bucket's source |
| Excluded | The bucket matched the exclude list and was left alone |
| None | No protection group exists for the source and `-cg` was not used |
| Error | The step failed. The reason is in `Details` (for example a missing policy, or an API error) |
| Preview-Added, Preview-Created, Preview-Excluded | The same outcomes reported by `-preview` runs, with nothing changed |

## Notes

* The source is refreshed (`protectionSources/refresh`) on each run, including `-preview` runs, so new buckets are discovered. This is the only change `-preview` makes.
* `-c` and `-cl` are only read when connecting to `helios.cohesity.com`. If `-v` is any other value, the script treats the `-v` value as the single cluster to process.
* Only buckets that are not already protected are considered. The exclude list does not remove protection from buckets that are already protected.
* Exclude list matching is a substring test against the CSV cells: the source name must appear within the first column and the bucket name must appear within the second. A bucket whose name is contained in an excluded bucket name (for example bucket `data` and an exclude entry `mydata`) is also excluded, so use full, distinct names.
* A line with only one column is ignored, so to exclude a whole source write `source,` (with the trailing comma).
* With `-cg -preview`, no group is created, so every unprotected bucket of a source with no group is reported as `Preview-Created`, even though a real run would create one group and add the remaining buckets to it.
* Each bucket is added with its own update of the protection group.
* New groups are created with object level ACL backup on and an alert policy for failures only.
* Errors are written to the CSV without quoting, so an API error message that contains a comma can shift columns for that row.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/Protect%20S3/autoProtectS3.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
