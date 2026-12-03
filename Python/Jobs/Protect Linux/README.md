# Add Physical Linux Servers to a File-Based Protection Group

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`protectLinux.py` adds one or more registered physical Linux (also AIX / Solaris, anything that is not a Windows host) servers to a file-based physical protection group. If the protection group does not exist it is created first; if it exists, the servers are added to it (or updated if they are already in it). The script connects through Helios (or directly to a cluster) using the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, reads and writes the group through the v2 `data-protect/protection-groups` API, and finds the servers in the cluster's registered physical sources.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `protectLinux.py`
* The servers must already be registered as physical sources on the cluster

## Components

* `protectLinux.py` - the script
* `pyhesity.py` - the Cohesity REST API helper module

## Create a New Protection Group

If no active protection group named `-j` exists, a new one is created. A policy (`-p`) is required in this case. The example below connects to Helios, selects `mycluster`, and creates group `job1` with one server, protecting all local drives, starting at 18:00, created paused, with alerts on failure and SLA violation:

```
python protectLinux.py -k -c mycluster -j job1 -s linux1.mydomain.com -p policy1 -a -st 18:00 -z -al kFailure -al kSlaViolation -ar user1@company.com -ar user2@company.com
```

Protect specific paths, with exclusions, for several servers listed in a file (one name per line):

```
python protectLinux.py -k -c mycluster -j job1 -l servers.txt -p policy1 -i /data -i /home -e /data/tmp -e /home/scratch
```

Add pre and post scripts (path on the server) to the new group, failing the backup if the pre script fails:

```
python protectLinux.py -k -c mycluster -j job1 -s linux1.mydomain.com -p policy1 -pre /opt/scripts/pre.sh -preargs "arg1 arg2" -prefail -post /opt/scripts/post.sh
```

## Add Servers to an Existing Protection Group

If a protection group with the name given by `-j` already exists (the name match is case-insensitive), the servers are added to it. The group must be a file-based physical protection group.

```
python protectLinux.py -k -c mycluster -j job1 -s linux2.mydomain.com -s linux3.mydomain.com -i /data -e /data/tmp
```

If a server is already in the group, its file paths are replaced with the include and exclude paths given on the command line (its previous include and exclude paths are discarded).

Add nested mount point types to skip:

```
python protectLinux.py -k -c mycluster -j job1 -s linux1.mydomain.com -t nfs -t cifs
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint or cluster (default is helios.cohesity.com) |
| -u, --username | Username (default is helios) |
| -d, --domain | Domain of the user (default is local) |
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
| -s, --servername | Registered server to protect (repeat the flag for more than one) |
| -l, --serverlist | Text file of servers to protect (one per line). At least one of -s or -l is required |

### File Paths

| Flag | Description |
| --- | --- |
| -a, --alllocaldrives | Protect all local drives (`$ALL_LOCAL_DRIVES`). Overrides -i and -n |
| -i, --include | Path to include (repeat the flag for more than one). Default is `/` if no includes are given |
| -n, --includefile | Text file of paths to include (one per line) |
| -e, --exclude | Path to exclude (repeat the flag for more than one) |
| -x, --excludefile | Text file of paths to exclude (one per line) |
| -mf, --metadatafile | Path of a metadata file on the server to use instead of include and exclude paths. When used, -i, -n, -e and -x are not applied |
| -t, --skipnestedmountpointtypes | Nested mount point type to skip, for example `nfs` (repeat the flag for more than one). Added to the server's existing list; new servers start with `autofs` in the list. Comment in the script notes this is for Cohesity 6.4 and above |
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
| -z, --paused | Create the group in a paused state |
| -al, --alerton | Run status that triggers an alert: `kFailure`, `kSuccess`, `kSlaViolation`, or `None` for no alerts (repeat the flag for more than one). Default is `kFailure` |
| -ar, --recipient | Email address to receive alerts (repeat the flag for more than one) |

### Pre and Post Scripts (new protection groups only)

| Flag | Description |
| --- | --- |
| -pre, --prescript | Path of a script on the server to run before the backup |
| -preargs, --prescriptargs | Arguments for the pre script |
| -pretimeout, --prescripttimeout | Pre script timeout in seconds (default is 900) |
| -prefail, --prescriptfail | Fail the backup if the pre script fails (by default the backup continues) |
| -post, --postscript | Path of a script on the server to run after the backup |
| -postargs, --postscriptargs | Arguments for the post script |
| -posttimeout, --postscripttimeout | Post script timeout in seconds (default is 900) |

## Notes

* Only the include and exclude path, mount point type and server membership are changed on an existing group. Policy, schedule, SLAs, indexing, alerts, pause state, global excludes and pre/post scripts are only set when the group is created.
* An exclude path is attached to the include path that contains it (the longest matching include). If no include path matches, the exclude is applied to every include path. With `-a`, excludes are attached to `$ALL_LOCAL_DRIVES`.
* Servers are matched by their registered name (case-insensitive, exact). A server that is not found, or that is a Windows host, is reported as `is not a registered Linux/AIX/Solaris server` and skipped; the remaining servers are still processed. Use `protectWindows.py` for Windows hosts.
* When creating a group, indexing (if `-ei` is used) uses a fixed set of include (`/`) and exclude paths (including `/var`, `/usr`, `/sys`, `/proc`, `/lib`, `/opt/splunk` and several Windows system folders). These cannot be changed with this script.
* If none of the listed servers are found and the group has no servers, the script prints `nothing protected` and exits with an error without creating or changing the group.
* The script does not print a success message after the group is created or updated. Verify the result in the Cohesity UI.
* Servers are protected as a file-based physical group (`kPhysical`, `kFile`).

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Jobs/Protect%20Linux/protectLinux.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
