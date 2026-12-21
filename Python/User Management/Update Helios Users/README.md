# Update or Query Cluster Access for Helios Users (SSO and Helios) Using Python

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`update_helios_sso_user.py` adds clusters to, removes clusters from, or queries the cluster access of one or more Helios users. It handles both kinds of Helios account: SSO (IdP) users, which are read from `idps/principals` and written back with a PUT to `idps/principals/<sid>`, and Helios users (the Helios-local accounts with domain `Helios`), which are read from the `users` API and written back with a PUT to `users`. If a person has both an SSO and a Helios account with the same name, both are processed. The cluster list comes from the Helios `cluster-mgmt/info` API. It connects to Helios through the [pyhesity](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) REST API wrapper.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* [`pyhesity.py`](https://github.com/bseltz-cohesity/scripts/tree/master/python/pyhesity) in the same directory as `update_helios_sso_user.py`
* A Helios connection with permission to manage SSO and Helios users

## Components

* `update_helios_sso_user.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## Usage

### Query a user's cluster access

```
python update_helios_sso_user.py -un user1@company.com -c all -a query
```

Prints, for each account found, `<user> (SSO)` or `<user> (Helios user)` followed by `has all cluster access`, `has no cluster access`, or the names of the clusters the account can access. A person with both account types is shown twice, once for each. Nothing is changed. (A cluster value is still required on the command line, see Notes.)

### Add a cluster to a user's access

```
python update_helios_sso_user.py -un user1@company.com -c mycluster -a add
```

### Remove a cluster from a user's access

```
python update_helios_sso_user.py -un user1@company.com -c mycluster -a remove
```

### Add multiple clusters to multiple users

```
python update_helios_sso_user.py -un user1@company.com -un user2@company.com -c mycluster1 mycluster2 -a add
```

### Give a user access to all clusters (current and future)

```
python update_helios_sso_user.py -un user1@company.com -c all -a add
```

### Use text files for users and clusters

```
python update_helios_sso_user.py -ul userlist.txt -cl clusternames.txt -a add
```

Each file has one entry per line. Blank lines are ignored. Files can be combined with `-un` / `-c` on the command line.

## Parameters

### Authentication

| Flag | Description |
| --- | --- |
| -v, --vip | DNS or IP of the Helios endpoint (optional, default is helios.cohesity.com) |
| -u, --username | Username (optional, default is helios) |
| -i, --useApiKey | Use an API key for authentication (optional) |
| -np, --noprompt | Do not prompt for a password (optional) |
| -mcm, --mcm | Accepted by the script but not used |

### Users

| Flag | Description |
| --- | --- |
| -un, --usernames | Helios user name to process (SSO or Helios account, e.g. `name@company.com`). Repeat the flag for multiple users, e.g. `-un user1@company.com -un user2@company.com` (required unless -ul is used) |
| -ul, --userlist | Text file of Helios user names (SSO or Helios accounts), one per line (required unless -un is used) |

### Clusters

| Flag | Description |
| --- | --- |
| -c, --clustername | One or more cluster names (space separated), or `all` (required unless -cl is used) |
| -cl, --clusterlist | Text file of cluster names, one per line (required unless -c is used) |

### Action

| Flag | Description |
| --- | --- |
| -a, --action | `add`, `remove` or `query` (optional, default is query) |

## Notes

* **What is changed.** With `-a add` or `-a remove` the script changes only the cluster access list of each named SSO or Helios user. No other user setting, role or cluster configuration is modified. `-a query` changes nothing.
* **A cluster is always required.** `-c` or `-cl` must be supplied even for `-a query`; the value is not used by a query, so `-c all` is a convenient placeholder.
* **`all` clusters.** `-c all` (on its own) with `-a add` grants all-cluster access, which includes clusters added to Helios later. `-c all` with `-a remove` is refused with the message `Cannot Remove All Clusters from a user`. `all` is only recognised when it is the only cluster value.
* **Removing from an all-cluster user.** If a user currently has all-cluster access and you remove one cluster, the user is converted to an explicit list of every cluster currently registered in Helios, minus the cluster you removed. Clusters registered later will no longer be included automatically.
* **Adding to an all-cluster user.** A user who already has all-cluster access is skipped for `-a add` (`already has all cluster access`).
* **SSO and Helios users.** Each name is looked up as an SSO (IdP) principal and also as a Helios user (domain `Helios`, read from the Helios `users` API and written back with a PUT to `users`). If a person has both accounts (same email), both are queried or updated, and the output labels each one `(SSO)` or `(Helios user)`. Updating Helios users has not been verified against every Helios release; try `-a query` and a single test user first.
* **Matching.** Cluster and user names are matched without regard to case, and leading/trailing spaces are ignored. Use the full user name, e.g. `name@company.com`. Users not found are listed at the end of the run, with a hint if the name has no `@` or if similar SSO principal names exist. A name is not found only if it matches neither an SSO principal nor a Helios user. Text files may be UTF-8 with or without a BOM.
* **Updates are written for every found user.** For `add` and `remove`, the user record is sent to Helios with a PUT for each user found, even when no change was needed.
* Removing the last remaining cluster from a user leaves an empty cluster list; this case has not been verified against Helios.
* Query output lists only clusters that are currently registered in Helios.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/User%20Management/Update%20Helios%20Users/update_helios_sso_user.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
