# Copy Custom Roles Between Cohesity Clusters Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`copyroles.py` copies one or more custom roles from a source cluster to a target cluster. It connects to Helios, selects the source cluster and reads its roles from the `roles` API, then selects the target cluster and creates each requested custom role there. If a role with the same name already exists on the target, it is left alone unless `-o` is used, in which case it is deleted and recreated from the source definition.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pyhesity.py`](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) in the same directory as `copyroles.py`
* Both clusters must be connected to Helios, and the Helios user (or API key) must be allowed to manage roles on them

## Components

* `copyroles.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Copy a role from one cluster to another

```
python copyroles.py -sc cluster1 -tc cluster2 -n "My Custom Role"
```

### Copy several roles

The `-n` flag can be repeated:

```
python copyroles.py -sc cluster1 -tc cluster2 -n "Role One" -n "Role Two"
```

### Copy roles listed in a text file (one role per line)

```
python copyroles.py -sc cluster1 -tc cluster2 -l rolelist.txt
```

### Overwrite roles that already exist on the target

```
python copyroles.py -sc cluster1 -tc cluster2 -n "My Custom Role" -o
```

### Authenticate with an API key

```
python copyroles.py -sc cluster1 -tc cluster2 -n "My Custom Role" -i
```

### What the output looks like

```
connecting to Helios
connecting to Source Cluster cluster1
connecting to target cluster cluster2
creating role Role One
role Role Two already exists
```

With `-o`, a role that already exists is reported as `updating role <name>` instead of `role <name> already exists`. If the delete or the re-create fails on the target, the script prints an `ERROR:` line naming the role and exits with status 1.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (optional, default is helios.cohesity.com) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -spwd, --sourcepassword | Accepted but not used, see Notes |
| -tpwd, --targetpassword | Accepted but not used, see Notes |

### Clusters

| Flag | Description |
| --- | --- |
| -sc, --sourcecluster | Name of the cluster to copy roles from (required) |
| -tc, --targetcluster | Name of the cluster to copy roles to (required) |

### Roles

| Flag | Description |
| --- | --- |
| -n, --rolename | Name (label) of a role to copy; can be repeated (required unless -l is used) |
| -l, --rolelist | Text file of role names (labels), one per line (required unless -n is used) |
| -o, --overwrite | Delete and recreate roles that already exist on the target (optional) |

## Notes

* **What is changed.** Only the target cluster is changed. On the target, each custom role that does not exist is created. With `-o`, a role that already exists is deleted and then created again from the source definition. Nothing is changed on the source cluster.
* **Only custom roles are copied.** Roles are matched by their label, case-insensitively. If you name a built-in role it is silently skipped, with no message. At least one role must be given with `-n` or `-l`, otherwise the script prints `No Roles selected to copy` and exits.
* **Role names are validated first.** If any requested role is not found on the source cluster, the script prints `roles not found: ...` and exits before making any change to the target.
* **Overwrite is delete then create.** With `-o` the existing role is deleted and a new one is posted as two separate calls. The script checks both results: if the delete fails it prints `ERROR: failed to delete existing role <name> ...` and exits, leaving the role as it was; if the re-create fails it prints `ERROR: failed to re-create role <name> ... role is now missing` and exits with the role missing on the target, and any remaining roles are not processed. Consider the effect on users that hold the role before overwriting.
* **Helios only.** Cluster selection uses Helios, so both clusters must be connected to Helios. The script has no `-u`, `-d` or `-p` flags, so it authenticates as the default user (`helios`, domain `local`) and prompts for the password or API key unless a stored one exists (see `pyhesity.py`).
* **Password flags are not used.** `-spwd` and `-tpwd` are accepted but never read.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Copy%20Roles/copyroles.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
