# Lock and Unlock a Cohesity Local User Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`lock_unlock_user.py` locks, unlocks, or locks and then immediately unlocks a local user account on a Cohesity cluster. It connects to Helios (or directly to a cluster), reads the local users with `GET users?domain=LOCAL`, sets the `isAccountLocked` property on the requested user, and saves the user with `PUT users`. If no action is given, the default is `both`.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pyhesity.py`](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) in the same directory as `lock_unlock_user.py`
* A user (or API key) that is allowed to modify users on the cluster

## Components

* `lock_unlock_user.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Lock and then unlock a user (default)

```
python lock_unlock_user.py -c mycluster -lu user1
```

### Lock a user

```
python lock_unlock_user.py -c mycluster -lu user1 -a lock
```

### Unlock a user

```
python lock_unlock_user.py -c mycluster -lu user1 -a unlock
```

### Connect directly to a cluster

When not using Helios or MCM, `-c` is not needed:

```
python lock_unlock_user.py -v mycluster.mydomain.net -u admin -lu user1 -a unlock
```

### What the output looks like

```
Updating user: user1

Account Locked successfully

Account Unlocked successfully
```

With `-a lock` or `-a unlock`, only the corresponding result line is shown. If the cluster does not return the updated user, the script prints `*** failed to lock user <name>` or `*** failed to unlock user <name>` instead.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Cohesity endpoint (optional, default is helios.cohesity.com) |
| -u, --username | Username used to connect (optional, default is helios) |
| -d, --domain | Domain of the user used to connect (optional, default is local) |
| -t, --tenant | Tenant ID to impersonate (optional) |
| -c, --clustername | Cluster to connect to (required when connecting to Helios or MCM) |
| -mcm, --mcm | Connect through MCM (optional) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -pwd, --password | Password or API key (optional, will prompt if omitted) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -m, --mfacode | MFA code for authentication (optional) |
| -e, --emailmfacode | Send an MFA code via email (optional) |

### User

| Flag | Description |
| --- | --- |
| -lu, --localusername | Name of the local user to lock or unlock (required) |
| -a, --action | `lock`, `unlock` or `both` (optional, default is both) |

## Notes

* **What is changed.** Only the `isAccountLocked` property of the one named local user is changed, by saving the user object back to the cluster. With `-a both`, the account is locked and then unlocked straight away, so it ends up unlocked.
* **Local users only.** The user is looked up among users in the LOCAL domain, case-insensitively. If the user is not found, the script prints `*** local user <name> not found` and exits.
* **Result messages.** `Account Locked successfully` or `Account Unlocked successfully` is printed when the cluster returns the updated user; otherwise a `*** failed to lock user` / `*** failed to unlock user` line is printed. With `-a both`, a failed lock does not stop the unlock attempt, so if only the unlock fails the account is left locked.
* **Helios and MCM.** `-c` is required when connecting to Helios (the default endpoint) or with `-mcm`; the script exits without it.
* **Use lock with care.** A locked user cannot log in until unlocked, so be careful with `-a lock`, especially on administrative accounts.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Lock-Unlock-User/lock_unlock_user.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
