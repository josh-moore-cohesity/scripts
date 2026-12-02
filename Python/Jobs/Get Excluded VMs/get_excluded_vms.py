#!/usr/bin/env python
"""Get List of Excluded VMs from each Backup Job, or check specific VMs

Without -vm / -vl: lists the VMs excluded from each VMware backup job (all clusters, or only -c / -cl).
With -vm / -vl: for each VM, reports its exclusions (explicit or by tag), the active protection group it is
protected in, its last backup and its VM tags. Only clusters that know the VM (Helios global search) are checked.
"""

# usage: ./get_excluded_vms.py -v helios.cohesity.com -i -c clustername
#        ./get_excluded_vms.py -v helios.cohesity.com -i -vm vmname -vm vmname2
#        ./get_excluded_vms.py -v helios.cohesity.com -i -vl vmlist.txt [-c clustername]

# import pyhesity wrapper module
from pyhesity import *
from datetime import datetime
import codecs
import csv
import os

# command line arguments
import argparse
parser = argparse.ArgumentParser()
parser.add_argument('-v', '--vip', type=str, default='helios.cohesity.com')
parser.add_argument('-u', '--username', type=str, default='helios')
parser.add_argument('-i', '--useApiKey', action='store_true')
parser.add_argument('-p', '--password', type=str, default=None)
parser.add_argument('-d', '--domain', type=str, default='local')
parser.add_argument('-x', '--exclude', action='append', type=str)
parser.add_argument('-xt', '--excludeTemplates', action='store_true')
parser.add_argument('-np', '--noprompt', action='store_true')
parser.add_argument('-mcm', '--mcm', action='store_true')
parser.add_argument('-m', '--mfacode', type=str, default=None)
parser.add_argument('-e', '--emailmfacode', action='store_true')
parser.add_argument('-c', '--clustername', action='append', type=str, default=None)
parser.add_argument('-cl', '--clusters', type=str, default=None)
parser.add_argument('-outputpath', '--outputpath', type=str, default='./ExcludedVMs')
parser.add_argument('-vm', '--vmname', action='append', type=str, default=None)
parser.add_argument('-vl', '--vmlist', type=str, default=None)
parser.add_argument('-debug', '--debug', action='store_true')

args = parser.parse_args()

vip = args.vip                 # cluster name/ip
username = args.username       # username to connect to cluster
domain = args.domain           # domain of username (e.g. local, or AD domain)
excludeTemplates = args.excludeTemplates  # boolean exclude templates or not
excludeRules = args.exclude    # list of substrings to exclude
useApiKey = args.useApiKey
password = args.password
noprompt = args.noprompt
mcm = args.mcm
mfacode = args.mfacode
emailmfacode = args.emailmfacode
clustername = args.clustername
clusterlist = args.clusters
outputpath = args.outputpath
vmnames = args.vmname
vmlist = args.vmlist
debug = args.debug

ENVIRONMENTS = ['kVMware', 'kGCP']

#DATE
now = datetime.now()
datetimestring = now.strftime("%m/%d/%Y %I:%M %p")
dateString = now.strftime("%Y-%m-%d-%I-%M-%S")

if excludeRules is None:
    excludeRules = []

# functions =============================================

# gather list function
def gatherList(param=None, filename=None, name='items', required=False):
    items = []
    if param is not None:
        for item in param:
            items.append(item)
    if filename is not None:
        f = open(filename, 'r')
        items += [s.strip() for s in f.readlines() if s.strip() != '']
        f.close()
    if required is True and len(items) == 0:
        print('no %s specified' % name)
        exit()
    return items

def getnodes(obj, parentid=0):
    """gather list of VMs and parent/child relationships"""
    global nodes
    global nodeParents
    nodes.append(obj)
    if parentid not in nodeParents.keys():
        nodeParents[parentid] = []
    if obj['protectionSource']['id'] not in nodeParents.keys():
        nodeParents[obj['protectionSource']['id']] = nodeParents[parentid] + [parentid]
    else:
        nodeParents[obj['protectionSource']['id']] = list(set(nodeParents[parentid] + [parentid] + nodeParents[obj['protectionSource']['id']]))
    if 'nodes' in obj:
        for node in obj['nodes']:
            getnodes(node, obj['protectionSource']['id'])

def get_vmware_tags_from_source(protection_source, vm_name=None):
    """
    Return a semicolon-separated list of VMware tag names for a VM.

    1) First try vmWareProtectionSource.tagAttributes on the protectionSource.
    2) If no tags found, fall back to searchvms?vmName=<vm_name> and parse tagAttributesVec / attributeMap.
    """
    tags = set()

    # -------------------------------
    # 1) Try tags on protectionSource
    # -------------------------------
    if isinstance(protection_source, dict):
        vmware_obj = (protection_source.get('vmWareProtectionSource') or
                      protection_source.get('vmwareProtectionSource') or {})

        for t in vmware_obj.get('tagAttributes', []):
            if not isinstance(t, dict):
                continue
            name = t.get('name')
            if name:
                tags.add(name)

    # If we already have tags, return them
    if tags:
        return ';'.join(sorted(tags))

    # --------------------------------------
    # 2) Fallback: use searchvms?vmName=NAME
    # --------------------------------------
    if not vm_name:
        vm_name = protection_source.get('name') if isinstance(protection_source, dict) else None
    if not vm_name:
        return ''

    try:
        search_result = api('get', f'/searchvms?vmName={vm_name}')

    except Exception as ex:
        # If search fails, just return what we have (likely nothing)
        # print(f"DEBUG: searchvms failed for {vm_name}: {ex}")
        return ';'.join(sorted(tags)) if tags else 'None'

    if not isinstance(search_result, dict):
        return ';'.join(sorted(tags)) if tags else 'None'

    # searchvms response typically has "vms": [ ... ]
    vms = search_result.get('vms') or []
    if not vms:
        return ';'.join(sorted(tags)) if tags else 'None'

    # Just take the first match with tag data (you can refine if needed)
    for vm in vms:
        if not isinstance(vm, dict):
            continue

        for t in vm.get('tagAttributesVec', []):
            if not isinstance(t, dict):
                continue
            name = t.get('name')
            if name:
                tags.add(name)

        # 2b) attributeMap with xKey == "VMware_tag"
        for attr in vm.get('attributeMap', []):
            if not isinstance(attr, dict):
                continue
            if str(attr.get('xKey')) == 'VMware_tag' and attr.get('xValue'):
                tags.add(str(attr['xValue']))

        # If we found tags for this VM, we can stop
        if tags:
            break

    return ';'.join(sorted(tags)) if tags else 'None'

# flatten a tag id list (may be a list of lists)
def flattenIds(raw):
    ids = []
    for entry in (raw or []):
        if isinstance(entry, list):
            ids += entry
        else:
            ids.append(entry)
    return ids


# find the first value in a nested dict whose key contains all the given words
def findKey(obj, *words):
    if isinstance(obj, dict):
        for key, value in obj.items():
            if all(w in key.lower() for w in words) and value:
                return value
        for value in obj.values():
            found = findKey(value, *words)
            if found:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = findKey(value, *words)
            if found:
                return found
    return None


# walk a protection source tree collecting names, children and VMs (with their tags)
def walkTree(node, names, children, vms):
    ps = node.get('protectionSource') or {}
    nodeid = ps.get('id')
    if nodeid is None:
        for child in node.get('nodes', []):
            walkTree(child, names, children, vms)
        return
    names[nodeid] = ps.get('name', str(nodeid))
    children.setdefault(nodeid, [])
    for key, value in ps.items():
        if key.lower().endswith('protectionsource') and isinstance(value, dict) and value.get('type') == 'kVirtualMachine':
            tags = {}
            for t in value.get('tagAttributes') or []:
                if isinstance(t, dict) and t.get('id') is not None:
                    tags[t['id']] = t.get('name', str(t['id']))
            vms[nodeid] = {'name': ps.get('name', str(nodeid)), 'tags': tags}
    for child in node.get('nodes', []):
        childid = (child.get('protectionSource') or {}).get('id')
        if childid is not None:
            children[nodeid].append(childid)
        walkTree(child, names, children, vms)


# all VM ids at or below a source id
def descendantVMs(sourceid, children, vms):
    result = set()
    stack = [sourceid]
    while stack:
        n = stack.pop()
        if n in vms:
            result.add(n)
        stack += children.get(n, [])
    return result


# match a VM from the cluster to the requested list (full name, or the short name before the first dot)
def matchVM(name, wanted):
    key = name.lower()
    if key in wanted:
        return wanted[key]
    short = key.split('.')[0]
    if short in wanted:
        return wanted[short]
    return None


# pyhesity returns None, 'error' or {'error': ...} when a call fails
def isError(response):
    return response is None or response == 'error' or (isinstance(response, dict) and 'error' in response)


# check a list of VMs: exclusions (explicit / tag), active protection group, last backup and VM tags
def runVMCheck(wanted, clusternames):
    # Get Clusters (clusterId -> cluster)
    clusterinfo = api('get', 'cluster-mgmt/info', mcmv2=True)
    if isError(clusterinfo) or 'cohesityClusters' not in clusterinfo:
        print('unable to retrieve cluster list from Helios (did you connect with -mcm?)')
        exit(1)
    allclusters = {c['clusterId']: c for c in clusterinfo['cohesityClusters']}

    # optional restriction to specific clusters (-c / -cl)
    clusterfilter = [c.lower() for c in clusternames]

    # Helios global search: find the clusters that have each VM's vCenter registered
    print('\nSearching Helios for %s VMs...' % len(wanted))
    vmClusters = {}    # requested VM -> set of cluster names
    vmSources = {}     # requested VM -> set of vCenter names
    notconnected = set()
    vmSkipped = set()     # requested VMs seen on a cluster that is disconnected from Helios
    vmObjectIds = {}      # (requested VM, cluster name) -> protection source ids of the VM on that cluster
    vmSearchPGs = {}      # (requested VM, cluster name) -> {protection group id: name} reported by the Helios search
    for n, requested in enumerate(wanted.values(), 1):
        if n % 100 == 0:
            print('  searched %s of %s' % (n, len(wanted)))
        search = api('get', 'data-protect/search/objects?searchString=%s&includeTenants=true' % requested, v=2, quiet=True)
        if isError(search) or not search.get('objects'):
            continue
        for obj in search['objects']:
            if obj.get('environment') not in ENVIRONMENTS or matchVM(obj.get('name', ''), {requested.lower(): requested}) is None:
                continue
            if debug:
                print('  DEBUG %s: %s' % (requested, {k: v for k, v in obj.items() if k != 'objectProtectionInfos'}))
            sourcename = (obj.get('sourceInfo') or {}).get('name')
            if debug:
                print('  DEBUG %s objectProtectionInfos: %s' % (requested, str(obj.get('objectProtectionInfos'))[:1500]))
            for opi in (obj.get('objectProtectionInfos') or []):
                c = allclusters.get(opi.get('clusterId'))
                if c is None:
                    continue
                if clusterfilter and c['clusterName'].lower() not in clusterfilter:
                    continue
                if c.get('isConnectedToHelios') is False:
                    notconnected.add(c['clusterName'])
                    vmSkipped.add(requested)
                    continue
                vmClusters.setdefault(requested, set()).add(c['clusterName'])
                if opi.get('objectId') is not None:
                    vmObjectIds.setdefault((requested, c['clusterName']), set()).add(opi['objectId'])
                for spg in (opi.get('protectionGroups') or []):
                    vmSearchPGs.setdefault((requested, c['clusterName']), {})[spg.get('id')] = spg.get('name')
                if sourcename:
                    vmSources.setdefault(requested, set()).add(sourcename)

    # only the clusters where a requested VM was found need to be searched
    clusternames = sorted(set(c for cs in vmClusters.values() for c in cs), key=str.lower)
    print('Found %s of %s VMs on %s clusters' % (len(vmClusters), len(wanted), len(clusternames)))
    if len(notconnected) > 0:
        print('Skipped (disconnected from Helios): %s' % ', '.join(sorted(notconnected)))

    # output files
    if not os.path.exists(outputpath):
        os.makedirs(outputpath)
    detailfile = os.path.join(outputpath, 'vm-exclusion-check-details-%s.csv' % dateString)
    summaryfile = os.path.join(outputpath, 'vm-exclusion-check-summary-%s.csv' % dateString)

    # results keyed by the VM name as it was requested
    notregistered = {}    # requested VM -> clusters that only know the VM from search, with no registered source for it (e.g. replicas)
    unverified = {}       # requested VM -> clusters where it could not be fully checked
    def markUnverified(vmlist, cluster):
        for v in vmlist:
            unverified.setdefault(v, set()).add(cluster)
    protectedIn = {name: set() for name in wanted.values()}    # requested VM -> 'protection group (cluster)' it is actively protected in
    lastBackup = {}       # requested VM -> (usecs, cluster, job name) of its most recent backup on any cluster
    vmTags = {name: set() for name in wanted.values()}         # requested VM -> VM tag names
    searchvmsCache = {}


    # cluster side search for a VM (includes snapshots from replication and from groups that no longer protect the VM)
    def clusterSearchVM(cluster, requested):
        key = (cluster, requested)
        if key not in searchvmsCache:
            found = api('get', 'searchvms?vmName=%s' % requested, quiet=True)
            items = []
            if not isError(found):
                for item in (found.get('vms') or []):
                    if matchVM((item.get('vmDocument') or {}).get('objectName', ''), {requested.lower(): requested}) is not None:
                        items.append(item)
            searchvmsCache[key] = items
        return searchvmsCache[key]


    # most recent backup time (usecs) in a search document
    def lastBackupUsecs(doc):
        best = 0
        for version in (doc.get('versions') or []):
            t = (version.get('instanceId') or {}).get('jobStartTimeUsecs') or version.get('snapshotTimestampUsecs') or 0
            best = max(best, t)
        return best


    # last backup from the snapshots of a protection source / object (includes replicas and groups that no longer protect it)
    def snapshotsLastBackup(objectid):
        resp = api('get', 'data-protect/objects/%s/snapshots' % objectid, v=2, quiet=True)
        best = (0, '')
        if isError(resp) or not isinstance(resp, dict):
            return best, 'error'
        for snap in (resp.get('snapshots') or []):
            t = snap.get('runStartTimeUsecs') or snap.get('snapshotTimestampUsecs') or 0
            if t > best[0]:
                best = (t, snap.get('protectionGroupName') or '')
        return best, '%s snapshots' % len(resp.get('snapshots') or [])


    runsCache = {}
    SUCCESS = ['ksuccessful', 'kwarning', 'succeeded', 'succeededwithwarning', 'successful', 'warning']


    # last successful backup of one object from the recent runs of a protection group
    def runsLastBackup(cluster, pgid, objectid):
        key = (cluster, pgid)
        if key not in runsCache:
            resp = api('get', 'data-protect/protection-groups/%s/runs?numRuns=5&includeObjectDetails=true' % pgid, v=2, quiet=True)
            runsCache[key] = None if isError(resp) or not isinstance(resp, dict) else (resp.get('runs') or [])
        best = 0
        for run in (runsCache[key] or []):
            for o in (run.get('objects') or []):
                if (o.get('object') or {}).get('id') != objectid:
                    continue
                info = (o.get('localSnapshotInfo') or {}).get('snapshotInfo') or {}
                if str(info.get('status', '')).lower() in SUCCESS:
                    best = max(best, info.get('startTimeUsecs') or (run.get('localBackupInfo') or {}).get('startTimeUsecs') or 0)
        return best


    def formatUsecs(usecs):
        return datetime.fromtimestamp(usecs / 1000000).strftime('%Y-%m-%d %H:%M') if usecs else ''


    foundOn = {name: set() for name in wanted.values()}    # clusters where the VM was confirmed in the source tree
    exclusions = {name: [] for name in wanted.values()}
    detailrows = []

    namewidth = max([len(c) for c in clusternames] + [10]) + 2


    # '1 VM' / '2 VMs'
    def plural(n, word):
        return '%s %s%s' % (n, word, '' if n == 1 else 's')


    # one result line per cluster
    def report(cluster, message):
        print('  %s %s' % (cluster.ljust(namewidth), message))


    # print a labeled list, one item per line
    def showField(label, items, empty):
        if len(items) == 0:
            print('      %s %s' % ((label + ':').ljust(14), empty))
            return
        for n, item in enumerate(items):
            print('      %s %s' % ((label + ':' if n == 0 else '').ljust(14), item))


    print('\nChecking clusters')
    for thiscluster in clusternames:
        heliosCluster(thiscluster)
        lightweight = False
        clusternotes = []
        clusterexcluded = set()

        onthiscluster = [r for r, cs in vmClusters.items() if thiscluster in cs]

        if LAST_API_ERROR() != 'OK':
            report(thiscluster, 'connection error, skipped')
            markUnverified(onthiscluster, thiscluster)
            continue

        # protection groups
        pgs = api('get', 'data-protect/protection-groups?environments=%s&isDeleted=false' % ','.join(ENVIRONMENTS), v=2, quiet=True)
        if isError(pgs):
            pgs = None
            clusternotes.append('could not read protection groups')
            markUnverified(onthiscluster, thiscluster)
        pgs = [] if pgs is None else (pgs.get('protectionGroups') or [])

        # the protection group each VM is actually protected in (inactive groups are replicas / failover-ready copies)
        # and its last backup, whether or not the group is active
        for r in onthiscluster:
            for pgid, pgname in vmSearchPGs.get((r, thiscluster), {}).items():
                match = [g for g in pgs if g.get('id') == pgid] or [g for g in pgs if g.get('name') == pgname]
                if len(match) == 0 or match[0].get('isActive') is not True:
                    continue
                protectedIn[r].add('%s (%s)' % (pgname, thiscluster))
            # last backup: 1) snapshots of the object, 2) recent runs of its active groups, 3) cluster search
            found = (0, '', '')
            for objectid in vmObjectIds.get((r, thiscluster), []):
                (t, job), note = snapshotsLastBackup(objectid)
                if debug:
                    print('  DEBUG %s object %s snapshots api: %s, last=%s' % (r, objectid, note, formatUsecs(t)))
                if t > found[0]:
                    found = (t, thiscluster, job)
            if found[0] == 0:
                for pgid, pgname in vmSearchPGs.get((r, thiscluster), {}).items():
                    match = [g for g in pgs if g.get('id') == pgid]
                    if len(match) == 0 or match[0].get('isActive') is not True:
                        continue
                    for objectid in vmObjectIds.get((r, thiscluster), []):
                        t = runsLastBackup(thiscluster, pgid, objectid)
                        if debug:
                            print('  DEBUG %s group runs %s: last=%s' % (r, pgname, formatUsecs(t)))
                        if t > found[0]:
                            found = (t, thiscluster, pgname)
            for item in clusterSearchVM(thiscluster, r):
                doc = item.get('vmDocument') or {}
                usecs = lastBackupUsecs(doc)
                if found[0] == 0 and usecs > 0:
                    found = (usecs, thiscluster, doc.get('jobName', ''))
                for t in (item.get('tagAttributesVec') or []):
                    if isinstance(t, dict) and t.get('name'):
                        vmTags[r].add(t['name'])
                if debug:
                    print('  DEBUG %s searchvms: job=%s versions=%s lastBackup=%s' % (r, doc.get('jobName'), len(doc.get('versions') or []), formatUsecs(usecs)))
            if found[0] > lastBackup.get(r, (0,))[0]:
                lastBackup[r] = found

        # protection source trees (VMs, their tags and parent/child relationships)
        # first try the full tree; if it fails (too large) or does not contain the VMs, use the lightweight lookup
        usefallback = False
        abort = False
        clustervms = {}
        for attempt in (1, 2):
            names = {}
            children = {}
            vms = {}
            if not usefallback:
                for env in ENVIRONMENTS:
                    sources = api('get', 'protectionSources?environments=%s' % env, quiet=True)
                    if isError(sources):
                        # the full tree can exceed the API message size limit on large vCenters
                        if env == 'kVMware':
                            usefallback = True
                        continue
                    if isinstance(sources, dict):
                        sources = sources.get('nodes') or sources.get('rootNodes') or []
                    for root in sources or []:
                        walkTree(root, names, children, vms)
                if usefallback:
                    lightweight = True

            if usefallback:
                # lighter fallback: folder/host hierarchy without VMs, then just the requested VMs by id
                hierarchy = api('get', 'protectionSources?environments=kVMware&excludeTypes=kVirtualMachine&includeVMFolders=true', quiet=True)
                if isError(hierarchy):
                    hierarchy = None
                elif isinstance(hierarchy, dict):
                    hierarchy = hierarchy.get('nodes') or hierarchy.get('rootNodes') or []
                if hierarchy is None:
                    abort = True
                    break
                for root in hierarchy:
                    walkTree(root, names, children, vms)
                for r in onthiscluster:
                    # source ids to try: from the Helios search first, then ask the cluster itself by name
                    loaded = False
                    for idsource in ('search', 'cluster'):
                        if idsource == 'search':
                            objectids = set(vmObjectIds.get((r, thiscluster), []))
                        else:
                            objectids = set()
                            for item in clusterSearchVM(thiscluster, r):
                                entity = ((item.get('vmDocument') or {}).get('objectId') or {}).get('entity') or {}
                                if entity.get('id') is not None:
                                    objectids.add(entity['id'])
                        for objectid in objectids:
                            nodes = api('get', 'protectionSources?id=%s' % objectid, quiet=True)
                            if isError(nodes):
                                continue
                            if isinstance(nodes, dict):
                                nodes = nodes.get('nodes') or nodes.get('rootNodes') or []
                            for node in nodes or []:
                                walkTree(node, names, children, vms)
                                loaded = True
                                # attach the VM under its parent so folder/host exclusions and tag scope resolve
                                parentid = (node.get('protectionSource') or {}).get('parentId')
                                vmid = (node.get('protectionSource') or {}).get('id')
                                if parentid is None:
                                    markUnverified([r], thiscluster)
                                elif vmid is not None:
                                    children.setdefault(parentid, [])
                                    if vmid not in children[parentid]:
                                        children[parentid].append(vmid)
                        if loaded:
                            break
                    if not loaded:
                        # the cluster knows the VM from Helios search but has no registered source for it (e.g. a replica)
                        notregistered.setdefault(r, set()).add(thiscluster)

            # which of the requested VMs live on this cluster
            clustervms = {}
            for vmid, vm in vms.items():
                requested = matchVM(vm['name'], wanted)
                if requested is not None and thiscluster in vmClusters.get(requested, set()):
                    clustervms[vmid] = requested
                    foundOn[requested].add(thiscluster)

            if len(clustervms) == 0 and not usefallback:
                usefallback = True
                lightweight = True
                continue
            break

        if abort:
            report(thiscluster, 'could not read the source hierarchy')
            markUnverified(onthiscluster, thiscluster)
            continue

        if len(clustervms) == 0:
            stillunknown = [r for r in onthiscluster if thiscluster not in notregistered.get(r, set())]
            message = []
            if len(stillunknown) < len(onthiscluster):
                message.append('%s (replica only, nothing to check)' % plural(len(onthiscluster) - len(stillunknown), 'VM'))
            if len(stillunknown) > 0:
                message.append('%s not found' % plural(len(stillunknown), 'VM'))
                markUnverified(stillunknown, thiscluster)
            report(thiscluster, '; '.join(message + clusternotes))
            continue
        for vmid, requested in clustervms.items():
            vmTags[requested].update(vms[vmid]['tags'].values())

        # tag id -> name
        tagnames = {}
        for vm in vms.values():
            tagnames.update(vm['tags'])

        for pg in sorted(pgs, key=lambda p: p.get('name', '').lower()):
            if pg.get('environment') not in ENVIRONMENTS:
                continue
            # inactive groups are replicas / failover-ready copies, not the live protection group
            if pg.get('isActive') is False:
                continue
            params = {}
            for key, value in pg.items():
                if key.lower().endswith('params') and isinstance(value, dict):
                    params = value

            excludeObjectIds = flattenIds(findKey(params, 'exclude', 'object'))
            excludeTagGroups = findKey(params, 'exclude', 'tag') or []
            if len(excludeObjectIds) == 0 and len(excludeTagGroups) == 0:
                continue

            found = []  # (vmid, exclusion type, detail)

            # explicit exclusions (the VM itself, or a folder/host/etc. above it)
            for excludedid in sorted(set(excludeObjectIds)):
                for vmid in descendantVMs(excludedid, children, vms):
                    if vmid not in clustervms:
                        continue
                    if excludedid == vmid:
                        found.append((vmid, 'Explicit', 'VM excluded directly'))
                    else:
                        found.append((vmid, 'Explicit (parent object)', names.get(excludedid, 'id %s' % excludedid)))

            # tag exclusions (only for VMs in the scope of the group)
            if len(excludeTagGroups) > 0:
                scoperoots = [params.get('sourceId')] if params.get('sourceId') is not None else [o.get('id') for o in params.get('objects', []) if o.get('id') is not None]
                if len(scoperoots) > 0:
                    scope = set()
                    for oid in scoperoots:
                        scope |= descendantVMs(oid, children, vms)
                else:
                    scope = set(vms.keys())
                # each entry is a group of tags (a VM must have every tag in a group); a plain id is a group of one
                groups = [g if isinstance(g, list) else [g] for g in excludeTagGroups]
                for vmid in scope:
                    if vmid not in clustervms:
                        continue
                    for group in groups:
                        if len(group) > 0 and all(t in vms[vmid]['tags'] for t in group):
                            found.append((vmid, 'Tag', ' + '.join(tagnames.get(t, 'tag id %s' % t) for t in group)))

            for vmid, etype, detail in found:
                requested = clustervms[vmid]
                row = [requested, vms[vmid]['name'], thiscluster, pg['name'], pg['environment'], etype, detail]
                if row not in detailrows:
                    detailrows.append(row)
                    exclusions[requested].append(row)
                    clusterexcluded.add(requested)

        nreg = len(set(clustervms.values()))
        parts = ['%s, %s excluded' % (plural(nreg, 'VM'), len(clusterexcluded))]
        if nreg < len(onthiscluster):
            parts.append('%s replica only' % plural(len(onthiscluster) - nreg, 'VM'))
        report(thiscluster, ' | '.join(parts + clusternotes))

    # summary
    print('\nResults')
    summaryrows = []
    for requested in wanted.values():
        if len(exclusions[requested]) > 0:
            status = 'Excluded'
        elif requested in unverified:
            status = 'Not verified'
        elif len(foundOn[requested]) > 0:
            status = 'Not excluded'
        elif requested in notregistered:
            status = 'Replica only'
        elif requested in vmClusters or requested in vmSkipped:
            status = 'Not verified'
        else:
            status = 'Not found'
        exclusionlist = sorted(set('%s (%s): %s - %s' % (r[3], r[2], r[5], r[6]) for r in exclusions[requested]), key=str.lower)
        protected = sorted(protectedIn[requested], key=str.lower)
        lb = lastBackup.get(requested)
        tags = sorted(vmTags[requested], key=str.lower)
        summaryrows.append([requested, status, '; '.join(exclusionlist), '; '.join(protected) if protected else 'Not protected', formatUsecs(lb[0]) if lb else '', lb[1] if lb else '', lb[2] if lb else '', '; '.join(tags), '; '.join(sorted(vmSources.get(requested, []))), '; '.join(sorted(vmClusters.get(requested, []))), '; '.join(sorted(unverified.get(requested, []))), '; '.join(sorted(notregistered.get(requested, [])))])
        notes = []
        if requested in unverified:
            notes.append('not verified on: %s' % ', '.join(sorted(unverified[requested])))
        if requested in notregistered:
            notes.append('replica only on: %s' % ', '.join(sorted(notregistered[requested])))
        if len(wanted) <= 25:
            print('\n  %s  [%s]' % (requested, status))
            showField('Exclusions', exclusionlist, 'none')
            showField('Protected in', protected, 'not protected in an active group')
            showField('Last backup', ['%s  (%s, %s)' % (formatUsecs(lb[0]), lb[1], lb[2])] if lb else [], 'none found')
            showField('VM tags', tags, 'none')
            if notes:
                showField('Notes', notes, '')
        else:
            print('  %s  [%s]  last backup: %s' % (requested, status, formatUsecs(lb[0]) if lb else 'none found'))

    counts = {}
    for r in summaryrows:
        counts[r[1]] = counts.get(r[1], 0) + 1
    print('\nTotals: %s excluded | %s not excluded | %s not verified | %s replica only | %s not found' % (counts.get('Excluded', 0), counts.get('Not excluded', 0), counts.get('Not verified', 0), counts.get('Replica only', 0), counts.get('Not found', 0)))

    # write results
    with codecs.open(detailfile, 'w', 'utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['Requested VM', 'VM Name', 'Cluster', 'Protection Group', 'Environment', 'Exclusion Type', 'Excluded By'])
        for row in sorted(detailrows, key=lambda r: (r[0].lower(), r[2].lower(), r[3].lower())):
            writer.writerow(row)

    with codecs.open(summaryfile, 'w', 'utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['VM', 'Exclusion Status', 'Exclusions (Protection Group (Cluster): Type - Excluded By)', 'Protected In (Active Protection Group (Cluster))', 'Last Backup', 'Last Backup Cluster', 'Last Backup Job', 'VM Tags', 'vCenter', 'Clusters Searched', 'Clusters Not Verified', 'Replica Only On'])
        for row in summaryrows:
            writer.writerow(row)

    print('\nSaved:\n  %s\n  %s\n' % (summaryfile, detailfile))

# end functions =========================================

# get list of clusters
clusternames = gatherList(clustername, clusterlist, name='clusters')

# authenticate

apiauth(vip=vip, username=username, domain=domain, password=password, useApiKey=useApiKey, helios=mcm, prompt=(not noprompt), mfaCode=mfacode, emailMfaCode=emailmfacode)

# end authentication =====================================================

# exit if not authenticated
if apiconnected() is False:
    print('authentication failed')
    exit(1)

# VM check mode (-vm / -vl)
if vmnames is not None or vmlist is not None:
    wanted = {}
    for v in gatherList(vmnames, vmlist, name='vms', required=True):
        wanted.setdefault(v.lower(), v)
    runVMCheck(wanted, clusternames)
    exit(0)

# Define outfile
outpath = "%s" % (outputpath)
os.makedirs(outpath, exist_ok=True)

if(clusterlist is not None):
    listname = os.path.splitext(os.path.basename(clusterlist))[0]
    outfile = os.path.join(outpath, 'excluded-vms-%s-%s.csv' % (dateString, listname))
else:
    outfile = os.path.join(outpath, 'excluded-vms-%s.csv' % dateString)
                           
f = codecs.open(outfile, 'w')

# Add headings to outfile
f.write("Cluster Name,Job Name,VM Name,VMware Tags\n")

#Get Clusters
if len(clusternames) > 0:
    clusternames = clusternames
else:
    clusters = api('get', 'cluster-mgmt/info',mcmv2=True)
    clusters = clusters['cohesityClusters']
    clusters = [c for c in clusters if c['isConnectedToHelios'] == True]
    clusternames = []
    for cluster in clusters:
        clusternames.append(cluster['clusterName'])

#Get info for each cluster
for cluster in clusternames:
    heliosCluster('-')
    if mcm or vip.lower() == 'helios.cohesity.com':
        
        print (cluster)
        
        #Connect to Cluster
        heliosCluster(cluster)
       
    if LAST_API_ERROR() != 'OK':
        continue

    #Cluster Info
    clusterinfo = api('get', 'cluster')
    if clusterinfo is None:
        print("API Error for", cluster, "...skipping")
        continue
    #Get Cluster ID
    clusterid = clusterinfo['id']

    #Define Exclude List
    excludedvms = []

    #Get Jobs
    jobs = api('get', 'protectionJobs?isDeleted=false&includeTenants=false&fetchRuns=false&includeLastRun=false&isActive=true')
    if 'error' in jobs:
        job_error_message = jobs['error'].replace('\n', '')
        print("Error Getting Jobs on %s" % cluster)
        continue
    for job in jobs:
        origclusterid = int(job['policyId'].split(':')[0])

        if job['environment'] == 'kVMware' and origclusterid == clusterid:
            print("looking for exclusions in job: %s..." % job['name'])

            parentId = job['parentSourceId']
            
            # get source info (vCenter)
            parentSource = api('get', 'protectionSources?allUnderHierarchy=true&excludeTypes=kResourcePool&id=%s&includeEntityPermissionInfo=true&includeVMFolders=true' % parentId)
            if parentSource is None:
                print("Error Getting Parent Source on %s for Job %s..skipping" % (cluster,job['name']))
                continue
            parentSource = parentSource[0]
            # gather list of VMs and parent/child relationships
            nodes = []
            parents = []
            nodeParents = {}
            getnodes(parentSource)
            
            #Get Excluded VM Info

            if 'excludeSourceIds' in job:
                for excludedid in job['excludeSourceIds']:
                    for node in nodes:
                        ps = node.get('protectionSource') or {}
                        if excludedid == ps.get('id'):
                            vm_name = ps.get('name', '')
                            vm_tags = get_vmware_tags_from_source(ps, vm_name)

                            line = f"{cluster},{job['name']},{vm_name},{vm_tags}"
                            excludedvms.append(line)
                            print(line)


                # dedupe
                excludedvms = list(set(excludedvms))

    #write results to file        
    for item in sorted(excludedvms):
        f.write('%s\n' % item)

f.close()
print('\nOutput saved to %s\n' % outfile)
