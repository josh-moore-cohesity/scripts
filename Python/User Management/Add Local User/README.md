# Add a Local User to Cohesity Clusters Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`add_local_user.py` creates a local user (domain LOCAL) with a single role on one or more Cohesity clusters. It connects to Helios (or directly to a cluster), selects each cluster in turn, creates the user through the `users` API if the user does not already exist, and can optionally exempt the user from MFA and generate an API key for the user (through the `users/<sid>/apiKeys` API). The new API key is either printed or saved with the credential store of `pyhesity.py`.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pyhesity.py`](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) in the same directory as `add_local_user.py`
* An administrative user (or API key) that is allowed to create users on the clusters

## Components

* `add_local_user.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Add a user to one cluster

```
python add_local_user.py -c cluster1 -n user1 -e user1@company.com -r COHESITY_OPERATOR
```

### Add a user to multiple clusters

```
python add_local_user.py -c cluster1 cluster2 -n user1 -e user1@company.com -r COHESITY_OPERATOR
```

### Add a user to clusters listed in a text file (one cluster per line)

```
python add_local_user.py -cl clusters.txt -n user1 -e user1@company.com -r COHESITY_OPERATOR
```

### Add a user and exempt the user from MFA

```
python add_local_user.py -c cluster1 -n user1 -e user1@company.com -r COHESITY_OPERATOR -x
```

### Add a user and generate an API key

The new API key is printed to the screen:

```
python add_local_user.py -c cluster1 -n user1 -e user1@company.com -r COHESITY_OPERATOR -g
```

### Add a user, generate an API key and store it

The API key is saved with `pyhesity` (as the stored password for the new user) instead of being printed:

```
python add_local_user.py -c cluster1 -n user1 -e user1@company.com -r COHESITY_OPERATOR -g -s
```

### Replace an existing API key

```
python add_local_user.py -c cluster1 -n user1 -e user1@company.com -g -o
```

### Specify the new user's password

If `-newpass` is omitted, the script prompts for the new password (with confirmation) the first time it needs to create a user:

```
python add_local_user.py -c cluster1 -n user1 -e user1@company.com -newpass 'MyNewPassword'
```

### What the output looks like

```
cluster1
creating user user1
New API Key: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
cluster2
User user1 already exists...
```

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Cohesity endpoint (optional, default is helios.cohesity.com) |
| -u, --username | Administrative username used to do the work (optional, default is helios) |
| -d, --domain | Domain of the administrative user (optional, default is local) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -p, --password | Password or API key of the administrative user (optional, will prompt if omitted) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -mcm, --mcm | Accepted but not passed to authentication, see Notes (optional) |

### Clusters

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names, space separated (required unless -cl is used) |
| -cl, --clusters | Text file of cluster names, one per line (required unless -c is used) |

### New User

| Flag | Description |
| --- | --- |
| -n, --newusername | Name of the local user to create (required) |
| -e, --emailaddress | Email address of the new user (required) |
| -newpass, --newpassword | Password for the new user (optional, will prompt if omitted) |
| -r, --role | Role to grant, matched against the role name or label (optional, default is COHESITY_VIEWER) |
| -x, --disablemfa | Exempt the new user from MFA (optional) |

### API Key

| Flag | Description |
| --- | --- |
| -g, --generateApiKey | Generate an API key for the user (optional) |
| -m, --moniker | Suffix for the API key name, which is named `<username>-<moniker>` (optional, default is key) |
| -s, --storeApiKey | Store the API key with pyhesity instead of printing it (optional) |
| -o, --overwrite | Delete an existing API key of the same name and create a new one (optional) |

## Notes

* **What is changed.** On each cluster the script creates one local user with one role, `restricted` set to false and no additional groups. It also creates (and with `-o`, deletes and recreates) the API key named `<username>-<moniker>` when `-g` is used. Nothing else is modified.
* **Existing users are not modified.** If a local user with the same name already exists on a cluster, the script prints `User <name> already exists...` and does not change the user's role, email, password or MFA setting. The `-g` API key step still runs for an existing user.
* **Cluster names are always required.** `-c` or `-cl` must supply at least one cluster name, even if you connect directly to a cluster with `-v`. When connected directly to a cluster, no cluster selection is made, so each name listed simply repeats the same steps against that one cluster. Cluster selection through Helios happens when the endpoint is `helios.cohesity.com`.
* **`-mcm` is only used for cluster selection.** The flag is not passed to the authentication call. It only triggers the cluster selection step, which is also triggered when the endpoint is `helios.cohesity.com`.
* **No MFA options for the admin login.** There are no `-m` or `-e` (email MFA) flags in this script; `-e` is the new user's email address. Use an API key (`-i`) if your administrative user requires MFA.
* **Role lookup.** The role is looked up on each cluster where the user is created. If it is not found, the script prints `Role <name> not found` and exits, so clusters later in the list are not processed.
* **New user password.** If `-newpass` is not given, the prompt appears once and the same password is reused for any later clusters.
* **API key already exists.** Without `-o`, an existing key with the same name stops the script with the message `api key already exists for <admin username>` (the name shown is the administrative user, not the new user), and remaining clusters are not processed.
* **Stored API keys.** With `-s`, the key is saved with `pyhesity` under the endpoint you connected to (`-v`), not under each cluster, and under the new user's name with domain local. When several clusters are processed through Helios, each key overwrites the previous stored entry.
* **API keys are shown in clear text.** Without `-s`, the generated key is printed to the console, so be careful where the output is logged.
* `-newpass` on the command line may be recorded in your shell history. Prefer the prompt where that matters.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Add%20Local%20User/add_local_user.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
