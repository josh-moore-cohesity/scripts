# Add Physical Windows Servers to a File-Based Protection Group

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`protectWindows.py` adds one or more registered physical Windows servers to a file-based physical protection group. If the protection group does not exist it is created first; if it exists, the servers are added to it (or updated if they are already in it). The script connects through Helios (or directly to a cluster) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, reads and writes the group through the v2 `data-protect/protection-groups` API, and finds the servers and their drives (mount points) in the cluster's registered physical sources.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `protectWindows.py`
* The servers must already be registered as physical sources on the cluster

## Components

* `protectWindows.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Create a New Protection Group

If no active protection group named `-j` exists, a new one is created. A policy (`-p`) is required in this case. The example below connects to Helios, selects `mycluster`, and creates group `job1` with one server, protecting all local drives, starting at 18:00, created paused, with alerts on failure and SLA violation:

```
python protectWindows.py -k -c mycluster -j job1 -s windows1.mydomain.com -p policy1 -a -st 18:00 -z -al kFailure -al kSlaViolation -ar user1@company.com -ar user2@company.com
```

Protect specific folders, with exclusions, for several servers listed in a file (one name per line):

```
python protectWindows.py -k -c mycluster -j job1 -l servers.txt -p policy1 -i C:\Data -i D:\ -e C:\Data\Temp -e "*:\Windows"
```

Create a group with quiesce enabled (continue the backup if quiesce fails), using `-fq` instead to fail the backup if quiesce fails:

```
python protectWindows.py -k -c mycluster -j job1 -s windows1.mydomain.com -p policy1 -a -q
```

## Add Servers to an Existing Protection Group

If a protection group with the name given by `-j` already exists (the name match is case-insensitive), the servers are added to it. The group must be a file-based physical protection group.

```
python protectWindows.py -k -c mycluster -j job1 -s windows2.mydomain.com -s windows3.mydomain.com -a
```

If a server is already in the group, its file paths are replaced with the include and exclude paths given on the command line (its previous include and exclude paths are discarded).

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
| -t, --tenant | Organization (tenant) to impersonate |
| -c, --clustername | Cluster to connect to. Required when connecting to Helios or MCM |
| -mcm, --mcm | Connect through MCM |
| -k, --useApiKey | Use an API key for authentication |
| -pwd, --password | Password or API key (will prompt if omitted and not using -np) |
| -np, --noprompt | Do not prompt for a password |
| -mfa, --mfacode | MFA code for authentication |
| -em, --emailmfacode | Send the MFA code by email |

### Servers and Protection Group

| Flag | Description |
| --- | --- |
| -j, --jobname | Name of the protection group to create or update. Required |
| -s, --servername | Registered Windows server to protect (repeat the flag for more than one) |
| -l, --serverlist | Text file of servers to protect (one per line). At least one of -s or -l is required |

### File Paths

Paths are written with drive letters, for example `C:\Data`. The script converts them to the cluster's `/C/Data` form.

| Flag | Description |
| --- | --- |
| -a, --alllocaldrives | Protect all local drives (`$ALL_LOCAL_DRIVES`). Overrides -i and -n |
| -i, --include | Path to include, for example `C:\Data` or `D:\` (repeat the flag for more than one). Must be on a drive of the server |
| -n, --includefile | Text file of paths to include (one per line) |
| -e, --exclude | Path to exclude, for example `C:\Data\Temp` (repeat the flag for more than one). Use `*:\path` to exclude the path on every drive of the server, for example `*:\Windows` |
| -x, --excludefile | Text file of paths to exclude (one per line) |
| -mf, --metadatafile | Path of a metadata file on the server to use instead of include and exclude paths. When used, -i, -n, -e and -x are not applied |
| -m, --skipnestedmountpoints | Skip nested mount points on each included path. Comment in the script notes this is for Cohesity 6.3 and below |
| -ge, --globalexclude | Global exclude path (repeat the flag for more than one). New groups only |
| -gx, --globalexcludefile | Text file of global exclude paths (one per line). New groups only |

### New Protection Group Settings

These apply only when the protection group is being created. They are ignored when adding servers to an existing group.

| Flag | Description |
| --- | --- |
| -p, --policyname | Protection policy name. Required when creating a group |
| -sd, --storagedomain | Storage domain name (default is DefaultStorageDomain) |
| -tz, --timezone | Time zone for the start time (default is US/Eastern) |
| -st, --starttime | Start time in `HH:MM` 24 hour format (default is 21:00) |
| -is, --incrementalsla | Incremental SLA in minutes (default is 60) |
| -fs, --fullsla | Full SLA in minutes (default is 120) |
| -ei, --enableindexing | Enable indexing on the group |
| -q, --quiesce | Enable quiesce, and continue the backup if quiesce fails |
| -fq, --forcequiesce | Enable quiesce, and fail the backup if quiesce fails. Takes precedence over -q |
| -z, --paused | Create the group in a paused state |
| -al, --alerton | Run status that triggers an alert: `kFailure`, `kSuccess`, `kSlaViolation` (repeat the flag for more than one). Default is `kFailure` |
| -ar, --recipient | Email address to receive alerts (repeat the flag for more than one) |

## Notes

* You must tell the script what to protect with `-a`, `-i`, `-n` or `-mf`. Unlike the Linux script, there is no usable default: with none of these, no file paths are generated for the server.
* Include paths that are not on one of the server's registered drives, and exclude paths that do not start with a drive letter (or `*:`) of the server, are silently skipped. An exclude path is only applied when it falls under one of the include paths (or when `-a` is used); otherwise it is dropped without a message.
* Only the include and exclude paths, and server membership are changed on an existing group. Policy, schedule, SLAs, indexing, quiesce, alerts, pause state and global excludes are only set when the group is created.
* Servers are matched by their registered name (case-insensitive, exact). A server that is not found, or that is not a Windows host, is reported as `is not a registered Windows server` and skipped; the remaining servers are still processed. Use `protectLinux.py` for Linux hosts. If no servers end up in the group, the script prints `nothing protected` and exits without changing anything.
* When creating a group, indexing (if `-ei` is used) uses a fixed set of include (`/`) and exclude paths (including `/Windows`, `/Program Files`, `/ProgramData`, `/$Recycle.Bin` and several Linux system folders). These cannot be changed with this script.
* The script does not print a success message after the group is created or updated. Verify the result in the Cohesity UI.
* Servers are protected as a file-based physical group (`kPhysical`, `kFile`).

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/Protect%20Windows/protectWindows.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
