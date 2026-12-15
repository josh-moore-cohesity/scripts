# Update Alert Notification Rules

Warning: this code is provided on a best effort basis and is not in any way officially supported or sanctioned by Cohesity. The code is intentionally kept simple to retain value as example code. The code in this repository is provided as-is and the author accepts no liability for damages resulting from its use.

`update_alert_notifications.py` manages Cohesity alert notification rules on one or more clusters (or all clusters reachable through Helios/MCM). It can:

* add and remove email delivery targets
* rename a rule
* add, remove or find individual alert types on a rule, or expand a rule to cover every alert type
* find which rules use a given email address or alert type

Rules can be limited by name (`-rulename`, repeatable); if omitted, every rule on the cluster is considered.

## Requirements

* Python 3
* [`requests`](https://pypi.org/project/requests/) (`pip install requests`)
* `pyhesity.py` in the same directory as `update_alert_notifications.py`

## Components

* `update_alert_notifications.py` - the main script
* `pyhesity.py` - the Cohesity REST API helper module

## How It Works

1. Authenticates once (directly to a cluster, or to Helios/MCM with `-mcm`).
2. For each cluster (the ones you name, or every Helios-connected cluster if you name none), switches context with `heliosCluster()` and fetches the rule list via `GET /irisservices/api/v1/public/alertNotificationRules`.
3. When connected through Helios, also sets a `clusterid` header (the numeric cluster ID) and `x-cohesity-service-context: Mcm` - matching what the Helios UI itself sends - so the write in step 5 is routed to the right cluster. (These headers are separate from `heliosCluster()`'s own `accessClusterId` header, which is enough to scope the GET but not the PUT.)
4. For each rule (optionally filtered to the names given by `-rulename`), applies the requested changes in memory: rename (`-updatename`), alert type changes (`-updatetypes`, `-addtype`, `-removetype`) and email changes (`-add`, `-remove`). Then runs any lookups (`-find`, `-findtype`) against the rule as it will be after those changes.
5. Any rule that changed is saved individually via `PUT /irisservices/api/v1/public/alertNotificationRules` with a single rule object as the body (including its `ruleId`) - the endpoint does not accept a bulk array of all rules, which is what caused the original `InvalidInput` error.

## Email Recipients

Add an email address to every alert notification rule on a cluster:

```
python update_alert_notifications.py -c cluster1 -add user1@company.com
```

Add an email address to one specific rule:

```
python update_alert_notifications.py -c cluster1 -rulename "Critical Alerts" -add user1@company.com
```

Add an email address to several specific rules:

```
python update_alert_notifications.py -c cluster1 -rulename "Critical Alerts" -rulename "Warning Alerts" -add user1@company.com
```

Remove an email address from every rule:

```
python update_alert_notifications.py -c cluster1 -remove user1@company.com
```

Add and remove email addresses in the same run:

```
python update_alert_notifications.py -c cluster1 -add user2@company.com -remove user1@company.com
```

Run against multiple clusters via Helios/MCM, reading cluster names from a file:

```
python update_alert_notifications.py -mcm -cl clusters.txt -add user1@company.com
```

Find every rule (on every Helios-connected cluster) that uses an email address, without changing anything:

```
python update_alert_notifications.py -mcm -find user1@company.com
```

## Alert Types

Alert types can be given by name (case-insensitive, for example `ClusterServiceGflagsFound`) or by numeric alert ID (for example `1025`). Both are checked against the script's built-in catalog before any cluster is contacted, and an unknown value stops the run with an error.

Add alert types to one rule:

```
python update_alert_notifications.py -c cluster1 -rulename "Critical Alerts" -addtype ClusterServiceGflagsFound -addtype 9061
```

Remove an alert type from every rule on a cluster:

```
python update_alert_notifications.py -c cluster1 -removetype ClusterServiceGflagsFound
```

Find every rule, on every Helios-connected cluster, that has an alert type selected, without changing anything:

```
python update_alert_notifications.py -mcm -findtype ClusterServiceGflagsFound
```

Expand a rule to cover every alert type (not just its current severities/categories filter):

```
python update_alert_notifications.py -c cluster1 -rulename "Critical Alerts" -updatetypes
```

Example `-findtype` output:

```
ClusterServiceGflagsFound is selected on 2 rule(s) across 2 cluster(s):
  cluster1 / Critical Alerts (7)
  cluster2 / All Alerts (9)
```

## Renaming a Rule

Rename a rule (e.g. to remove a space that the UI rejects on save):

```
python update_alert_notifications.py -c cluster1 -rulename "Critical Alerts" -updatename "CriticalAlerts"
```

## Authentication Parameters

| Flag | Description |
|---|---|
| `-v, --vip` | (optional) cluster or Helios/MCM address (defaults to `helios.cohesity.com`) |
| `-u, --username` | (optional) name of user to connect with (defaults to `helios`) |
| `-d, --domain` | (optional) your AD domain (defaults to `local`) |
| `-i, --useApiKey` | (optional) use an API key for authentication |
| `-pwd, --password` | (optional) will use cached password/key or will be prompted |
| `-np, --noprompt` | (optional) do not prompt for password |
| `-mcm, --mcm` | (optional) connect through Helios/MCM |
| `-m, --mfacode` | (optional) TOTP MFA code |
| `-e, --emailmfacode` | (optional) send MFA code via email |

## Cluster Selection Parameters

| Flag | Description |
|---|---|
| `-c, --clustername` | (optional) space separated list of cluster names |
| `-cl, --clusters` | (optional) text file of cluster names, one per line |

If neither is given, every cluster connected to Helios is used.

## Rule Selection and Update Parameters

| Flag | Description |
|---|---|
| `-rulename` | (optional, repeatable) name of a specific alert notification rule to work on; if omitted, all rules are used |
| `-add` | (optional, repeatable) email address to add as a delivery target |
| `-remove` | (optional, repeatable) email address to remove as a delivery target |
| `-updatename` | (optional) new name to give the rule; requires exactly one `-rulename` to be specified |
| `-updatetypes` | (optional) set the rule's `alertTypeList`/`alertNames` to the full catalog of alert types, so it fires on every alert type rather than whatever subset it's currently scoped to |
| `-addtype` | (optional, repeatable) alert name or ID to add to the rule's alert types; alerts the rule already has are skipped |
| `-removetype` | (optional, repeatable) alert name or ID to remove from the rule's alert types; other alert types are left alone. Cannot be combined with `-addtype` for the same alert |

## Lookup Parameters

| Flag | Description |
|---|---|
| `-find` | (optional) email address to look for; lists the rules (cluster, rule name and rule ID) that have it as a delivery target. Case-insensitive, exact address |
| `-findtype` | (optional, repeatable) alert name or ID to look for; lists the rules (and the number of clusters) that have it selected |
| `-debug` | (optional) log full request/response payloads to `cohesity-har-file.txt` for troubleshooting API errors |

## Notes

* If a rule fails to save, the script prints the API error and that rule's payload to aid troubleshooting.
* `-c` and `-cl` can be combined; the two lists are merged.
* Each changed rule is saved with its own `PUT` call (single rule object as the body), not a single bulk `PUT` with the full rule array.
* `-find` and `-findtype` only report; they change nothing unless you also pass an edit flag. When combined with an edit flag in the same run, the lookup sees each rule as it will be after the edits, so a rule that has the address or alert removed in that run will not be reported.
* `-updatetypes` uses a hardcoded catalog of alert type ids/names captured from a live cluster. `-addtype`, `-removetype` and `-findtype` use the catalog plus whatever the cluster reports.
* The catalog intentionally leaves out `ProtectionGroupFailed`, so `-updatetypes` does not enable it.
* If `-updatetypes` is combined with `-removetype`, the full catalog is applied first and the removal happens after.
* A rule set to **All** alert types has no alert types listed. `-findtype` reports it as a match (tagged `[All alert types]`), `-removetype` expands it to every alert type defined on the cluster minus the alerts being removed, and `-addtype` leaves it alone (it already covers everything).
* For each cluster the script reads the full alert type list from the cluster (`GET /v2/alert-types`, falling back to `/public/alertTypes`). That list is what an All rule is expanded to, so it includes `ProtectionGroupFailed` and any alert types added in newer releases. It is also merged into the name/id lookup, so `-addtype`, `-removetype` and `-findtype` accept those alerts. If the cluster list can't be read, the built-in catalog is used and a warning is printed.
* `-updatetypes` still uses the built-in catalog only, so it keeps leaving out `ProtectionGroupFailed`.
* Try alert type changes on a single rule first (with `-rulename`) and check the result in Helios before running against every cluster.

## Download

```
curl -O https://raw.githubusercontent.com/josh-moore-cohesity/scripts/refs/heads/main/Python/Alerts/Notifications/update_alert_notifications.py
curl -O https://raw.githubusercontent.com/cohesity/community-automation-samples/main/python/pyhesity.py
```
