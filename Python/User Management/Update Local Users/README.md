# Update Local Users on One or More Cohesity Clusters Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`update_local_user.py` updates one or more existing local users on one or more Cohesity clusters. For each cluster and each user it can change the user's role, set a new password, set the email address, enable or disable MFA, and generate (or replace) an API key. It looks users up with the cluster `users` API, applies the changes to the user object and writes it back with a PUT to `users`. API keys are created through `users/<sid>/apiKeys`. It connects through the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper, directly or via Helios.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pyhesity.py`](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) in the same directory as `update_local_user.py`
* An account with permission to modify users on the target clusters

## Components

* `update_local_user.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Known Issue

As written, the script defines the `-np` option twice (`--noprompt` and `--newpassword`). Python's argparse rejects this with `argument -np/--newpassword: conflicting option string: -np` as soon as the script starts, so the script will not run until one of the two definitions is changed (for example by giving one of them a different short flag). The usage below describes what the script does once that conflict is resolved.

## Usage

### Update a user's role on one cluster

```
python update_local_user.py -c mycluster -n user1 -r operator
```

### Update a user on multiple clusters

```
python update_local_user.py -c mycluster1 mycluster2 -n user1 -r operator
```

### Update multiple users on multiple clusters

```
python update_local_user.py -c mycluster1 mycluster2 -n user1 user2 -r operator
```

### Use text files for users and clusters

```
python update_local_user.py -cl clusternames.txt -nl usernames.txt -r viewer
```

Each file has one entry per line. Blank lines are ignored.

### Disable or enable MFA for a user

```
python update_local_user.py -c mycluster -n user1 -r viewer -x
python update_local_user.py -c mycluster -n user1 -mfa
```

### Set the email address

```
python update_local_user.py -c mycluster -n user1 -e user1@company.com
```

### Generate a new API key (replacing an existing one)

```
python update_local_user.py -c mycluster -n user1 -r operator -e user1@company.com -g -o
```

The new API key is printed to the screen. Add `-s` to store it with pyhesity instead of printing it.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the endpoint to connect to (optional, default is helios.cohesity.com) |
| -u, --username | Admin user used to do the work (optional, default is helios) |
| -d, --domain | Domain of the admin user (optional, default is local) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -p, --password | Password or API key of the admin user (optional, will prompt if omitted) |
| -mcm, --mcm | Connect through MCM/Helios and select each cluster with `-c` (optional) |
| -np, --noprompt | Do not prompt for a password (optional; see Known Issue) |

### Clusters and users

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names (space separated) (required unless -cl is used) |
| -cl, --clusters | Text file of cluster names, one per line (required unless -c is used) |
| -n, --existingusername | One or more local user names (space separated) to update (required unless -nl is used) |
| -nl, --existingusernamelist | Text file of local user names, one per line (required unless -n is used) |

### Changes to apply

| Flag | Description |
| --- | --- |
| -r, --role | Role to assign. Matched against the role name or label, case-insensitive (optional) |
| -np, --newpassword | Prompt for a new password for the user (optional; see Known Issue) |
| -e, --emailaddress | Email address to set on the user (optional) |
| -x, --disablemfa | Exempt the user from MFA (optional) |
| -mfa, --enablemfa | Enable MFA for the user (optional) |

### API key

| Flag | Description |
| --- | --- |
| -g, --generateApiKey | Generate a new API key for the user (optional) |
| -m, --moniker | Suffix for the API key name (optional, default is key). The key is named `<username>-<moniker>` |
| -o, --overwrite | If a key with that name already exists, delete it and create a new one (optional) |
| -s, --storeApiKey | Store the new key with pyhesity (`setpwd`) instead of printing it (optional) |

## Notes

* **What is changed.** For every user found, the script sends the user record back to the cluster even if no change flag was given. Depending on the flags it changes:
  * **Role** (`-r`): the user's roles are replaced with the single role given. Any other roles the user had are removed.
  * **Password** (`-np/--newpassword`): the user's password is replaced with the one you type at the prompt. The script prompts for each user on each cluster.
  * **Email** (`-e`): the user's email address is replaced.
  * **MFA** (`-x` or `-mfa`): the user's MFA setting is set to exempt (`-x`) or not exempt (`-mfa`), and the TOTP setup flag is set to false in both cases. If both flags are given, `-x` wins.
  * **API key** (`-g`): a new key is created, and with `-o` an existing key of the same name is deleted first.
* **Cluster selection.** When connecting to Helios (the default vip) or with `-mcm`, each cluster in `-c` / `-cl` is selected in turn. `-c` or `-cl` is always required. When connecting directly to a cluster, no cluster is selected, so the same cluster is processed once for every cluster name given.
* **Users.** User names are matched without regard to case, and only existing users are updated. Users that are not found are reported as `User <name> Not Found...`. This script does not create users.
* **Role not found.** If the role does not exist on a cluster, the script prints `Role <role> not found` and stops. Users and clusters processed before that point have already been updated.
* **API keys.** The key name is `<username>-<moniker>`. Without `-o`, if the key already exists the script prints `api key already exists for ...` and stops. With `-g` and a user that is not found, the script will fail with an error rather than skip the user.
* **-s (store key).** The key is stored with pyhesity's `setpwd` for the endpoint you connected to (`-v`) and the user name, in the pyhesity password file next to `pyhesity.py`. When running against several clusters through Helios the stored entry is overwritten by each cluster's key, so only the last key is kept.
* After a user is updated, the user is looked up again restricted to the `local` domain before the API key is generated.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Update%20Local%20Users/update_local_user.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
