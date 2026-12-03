# Audit Helios Roles and Privileges Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

This folder contains two read-only reporting scripts that show which Helios roles contain which privileges. Both read the Helios `roles`, `privileges` and (for the audit script) `users` endpoints through the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper and write the results to a CSV file in the current directory. Neither script changes anything in Helios.

* `helios_role_permissions.py` builds a full matrix of every privilege against every role (YES/NO).
* `audit_helios_privileges.py` looks up a single privilege and lists the roles that contain it, the users that hold one of those roles, or both.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as the scripts
* A Helios connection (the scripts query the Helios API for roles, privileges and users)

## Components

* `helios_role_permissions.py` - writes a privilege-by-role matrix for all privileges and roles
* `audit_helios_privileges.py` - reports the roles and/or users that have a specific privilege
* `pyhesity.py` - the Cohesity REST API helper module

## Privilege and Role Matrix

### Get every privilege and the roles that contain it

```
python helios_role_permissions.py
```

The script prints `Output saved to helios-roles-<date>.csv` when it finishes. The CSV has a header of `CATEGORY,PRIVILEGES` followed by one column per role (role names in alphabetical order). Each row is one privilege (sorted by category) with `YES` or `NO` under each role.

## Privilege Audit

### Get the roles that have a privilege

```
python audit_helios_privileges.py -priv mcm_unregister -showroles
```

Role names are printed to the screen and written to `helios-roles-<priv>-<date>.csv` with the columns `Category`, `Name` (the privilege name) and `Role`.

### Get the users that have a privilege

```
python audit_helios_privileges.py -priv mcm_unregister -showusers
```

Users that hold a role containing the privilege are printed to the screen and written to `helios-users-<priv>-<date>.csv` with the columns `User`, `Role` and `Domain`.

### Get both the roles and the users

```
python audit_helios_privileges.py -priv mcm_unregister -showroles -showusers
```

## Parameters

### Authentication (both scripts)

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the endpoint to connect to (optional, default is helios.cohesity.com) |
| -u, --username | Username (optional, default is helios) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -mcm, --mcm | Pass the Helios/MCM flag to the pyhesity authentication call (optional) |
| -np, --noprompt | Do not prompt for a password (optional) |

### Audit options (`audit_helios_privileges.py` only)

| Flag | Description |
| --- | --- |
| -priv, --privilege | Name of the privilege to look up (required). Matched as a case-insensitive substring of the privilege name |
| -showroles, --showroles | List the roles that contain the privilege (at least one of -showroles / -showusers is required) |
| -showusers, --showusers | List the users that have a role containing the privilege (at least one of -showroles / -showusers is required) |

`helios_role_permissions.py` has no options other than the authentication flags.

## Notes

* **Read only.** Neither script creates, modifies or deletes any role, privilege or user. The only files written are the CSV reports.
* **Output location.** CSV files are written to the current working directory and are named with the date the script was run (`YYYY-MM-DD`). A file with the same name from the same day is overwritten.
* **Privilege matching.** `-priv` is matched as a substring of the privilege name. If more than one privilege matches, only the first match is reported, so use a specific name (for example the full privilege name) to avoid ambiguity. If nothing matches, the script prints `<priv> privilege not found` and exits.
* **-showroles or -showusers is required.** If neither is given, `audit_helios_privileges.py` prints a message and exits without querying anything.
* **Users may be listed more than once.** When a privilege is held by several roles, a user holding one of the earlier roles can appear again in the user report (and on screen) for each additional matching role. De-duplicate the CSV if you need a unique list of users.
* **Role shown on screen for users.** The on-screen user list shows the first role assigned to the user, which is not necessarily the role that grants the privilege. The CSV `Role` column shows the matching role.
* The scripts always query the Helios endpoints, so the connection needs to be to Helios (the default) or MCM.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Role%20Permissions%20Audit/helios_role_permissions.py
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Role%20Permissions%20Audit/audit_helios_privileges.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
