#!/usr/bin/env python

from pyhesity import *
import argparse
import codecs
from datetime import datetime

parser = argparse.ArgumentParser()
parser.add_argument('-v', '--vip', type=str, default='helios.cohesity.com')
parser.add_argument('-u', '--username', type=str, default='helios')
parser.add_argument('-i', '--useApiKey', action='store_true')
parser.add_argument('-mcm', '--mcm', action='store_true')
parser.add_argument('-np', '--noprompt', action='store_true')
parser.add_argument('-c', '--clustername', nargs='+', type=str, default=None)
parser.add_argument('-cl', '--clusterlist', type=str, default=None)
parser.add_argument('-un', '--usernames', type=str, default=None, action='append')
parser.add_argument('-ul', '--userlist', type=str, default=None)
parser.add_argument('-a', '--action', type=str, default='query', choices=['add', 'remove', 'query'])

args = parser.parse_args()

vip = args.vip
username = args.username
mcm = args.mcm
useApiKey = args.useApiKey
noprompt = args.noprompt
clustername = args.clustername
clusterlist = args.clusterlist
usernames = args.usernames
userlist = args.userlist
action = args.action

# gather list function
def gatherList(param=None, filename=None, name='items', required=True):
    items = []
    if param is not None:
        for item in param:
            items.append(item)
    if filename is not None:
        f = open(filename, 'r', encoding='utf-8-sig')  # utf-8-sig strips a BOM from the first line
        items += [s.strip() for s in f.readlines() if s.strip() != '']
        f.close()
    if required is True and len(items) == 0:
        print('no %s specified' % name)
        exit()
    return items

# get list of clusters
clusternames = gatherList(clustername, clusterlist, name='Clusters', required=True)

# get list of users
usernames = gatherList(usernames, userlist, name='Users', required=True)

#Exit if Removing all clusters from a user was attempted.
if clusternames == ['all'] and action == 'remove':
    print("Cannot Remove All Clusters from a user")
    exit()

# authentication =========================================================
apiauth(vip=vip, username=username, useApiKey=useApiKey, prompt=(not noprompt))

# exit if not authenticated
if apiconnected() is False:
    print('authentication failed')
    exit(1)

# end authentication =====================================================

#Get Clusters
clusterinfo = api('get', 'cluster-mgmt/info',mcmv2=True)
clusterinfo = clusterinfo['cohesityClusters']

#Capture all Cluster IDs
clusterids = []
for cluster in clusterinfo:
    clusterid = cluster['clusterId']
    clusterincid = cluster['clusterIncarnationId']
    clusterids.append('%s:%s' % (clusterid, clusterincid))

#Get IDP(SSO) Users
idpusers = api('get', 'idps/principals', mcmv2=True)
idpusers = idpusers['principals']
print('Found %s SSO principals in Helios' % len(idpusers))

#Get Helios (non-SSO) Users
heliosusers = api('get', 'users', mcm=True) or []

issues = []

# process one account: an SSO principal (heliosuser is None) or a Helios local user
# (idpuser is then a normalized copy: name, sid, clusters as 'id:incarnationId' strings)
def processAccount(user, idpuser, heliosuser):
    kind = 'Helios user' if heliosuser is not None else 'SSO'

    #Users with no clusters assigned return None instead of an empty list
    if idpuser.get('clusters') is None:
        idpuser['clusters'] = []

    #Query Cluster Access
    if action == "query":
        if idpuser['clusters'] == ['-1:-1']:
            print("%s (%s) has all cluster access" % (user, kind))
        elif len(idpuser['clusters']) == 0:
            print("%s (%s) has no cluster access" % (user, kind))
        else:
            print("%s (%s) has access to:" % (idpuser['name'], kind))
            userclusters = idpuser['clusters']

            for cluster in userclusters:
                clusterid = cluster.split(':')[0]
                for record in clusterinfo:
                    if record['clusterId'] == int(clusterid):
                        print(record['clusterName'])
        return

    #Skip if adding "all" clusters and user already has "all" cluster access
    if idpuser['clusters'] == ['-1:-1'] and action == "add":
        print("%s (%s) already has all cluster access" % (idpuser['name'], kind))
        return

    #Set user sid
    usersid = idpuser['sid']

    #Add all clusters to user if clusters = all
    if clusternames == ['all'] and action == "add":
        print("Adding all clusters for", idpuser['name'])
        idpuser['clusters'] = ['-1:-1']
    
    #Add/Remove individual clusters to/from user
    else:
        for cluster in clusternames:
            try:
                newcluster = [c for c in clusterinfo if c['clusterName'].lower() == cluster.lower()][0]
            except:
                print("Cluster %s not found" % cluster)
                continue
            if len(newcluster) == 0:
                print("Cluster %s not found" % cluster)
                continue
            newclusterid = newcluster['clusterId']
            newclusterincid = newcluster['clusterIncarnationId']
            
            #Add Cluster(s) to User
            if action == "add" and ('%s:%s' % (newclusterid, newclusterincid)) not in idpuser['clusters']:
                print("Adding %s for %s" % (cluster, idpuser['name']))
                idpuser['clusters'].append('%s:%s' % (newclusterid, newclusterincid))

            elif action == "add" and ('%s:%s' % (newclusterid, newclusterincid)) in idpuser['clusters']:
                print("%s already has access to %s" % (idpuser['name'], cluster))
                continue
    
            #Remove Cluster from User
            if action == "remove":
                #If going from "all" clusters to specific clusters
                if idpuser['clusters'] == ['-1:-1']:
                    idpuser['clusters'].remove('-1:-1')
                    for id in clusterids:
                        idpuser['clusters'].append(id)
                if ('%s:%s' % (newclusterid, newclusterincid)) not in idpuser['clusters']:
                    print("Cluster %s not in %s Access List" % (cluster, idpuser['name']))
                    continue
                print("Removing %s from %s" % (cluster, idpuser['name']))
                idpuser['clusters'].remove('%s:%s' % (newclusterid, newclusterincid))    

    #API Call to update User
    if heliosuser is not None:
        heliosuser['clusterIdentifiers'] = [{'clusterId': int(c.split(':')[0]), 'clusterIncarnationId': int(c.split(':')[1])} for c in idpuser['clusters']]
        api('put', 'users', heliosuser, mcm=True)
    else:
        api('put', 'idps/principals/%s' % usersid, idpuser, mcmv2=True)

# look up each user: a person can have an SSO principal, a Helios (local) user, or both
for user in usernames:
    key = user.strip().lower()
    # SSO principal: match case-insensitively on name
    idpuser = next((u for u in idpusers if (u.get('name') or '').strip().lower() == key), None)
    # Helios user: domain is 'Helios' (or 'LOCAL'), never an SSO domain; matched on username or username@domain
    heliosuser = next((u for u in heliosusers if (u.get('domain') or '').lower() in ('helios', 'local') and key in (u['username'].lower(), ('%s@%s' % (u['username'], u['domain'])).lower())), None)

    if idpuser is None and heliosuser is None:
        print("User %s not found" % user)
        if '@' not in user:
            print("  note: '%s' has no '@' - usernames look like name@domain.com" % user)
        # hint: show principals that share the same local part (before the @)
        localpart = key.split('@')[0]
        similar = [u.get('name') for u in idpusers if localpart and localpart in (u.get('name') or '').lower()]
        if len(similar) > 0:
            print("  similar principals: %s" % ', '.join(similar))
        issues.append("%s\n" % user)
        continue

    if idpuser is not None:
        processAccount(user, idpuser, None)

    if heliosuser is not None:
        # present cluster access in the same 'id:incarnationId' form used for SSO principals
        normalized = {
            'name': heliosuser['username'],
            'sid': heliosuser['sid'],
            'clusters': ['%s:%s' % (c.get('clusterId', -1), c.get('clusterIncarnationId', -1)) for c in (heliosuser.get('clusterIdentifiers') or [])]
        }
        processAccount(user, normalized, heliosuser)

if len(issues) > 0:
    print("\nThe following users were not found:\n")
    for user in issues:
        print(user)