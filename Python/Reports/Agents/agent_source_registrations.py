#!/usr/bin/env python
"""Report Agent Based Source Registrations (status and agent version) on all Helios connected clusters"""

# usage: ./agent_source_registrations.py -i -np
#        ./agent_source_registrations.py -i -np -c cluster1 cluster2
#        ./agent_source_registrations.py -i -np -env kPhysical kSQL

### import pyhesity wrapper module
from pyhesity import *
from datetime import datetime
import codecs
import csv
import os

### command line arguments
import argparse
parser = argparse.ArgumentParser()
parser.add_argument('-v', '--vip', type=str, default='helios.cohesity.com')
parser.add_argument('-u', '--username', type=str, default='helios')
parser.add_argument('-d', '--domain', type=str, default='local')
parser.add_argument('-c', '--clustername', nargs='+', type=str, default=None)
parser.add_argument('-cl', '--clusters', type=str, default=None)
parser.add_argument('-mcm', '--mcm', action='store_true')
parser.add_argument('-i', '--useApiKey', action='store_true')
parser.add_argument('-pwd', '--password', type=str, default=None)
parser.add_argument('-np', '--noprompt', action='store_true')
parser.add_argument('-m', '--mfacode', type=str, default=None)
parser.add_argument('-e', '--emailmfacode', action='store_true')
parser.add_argument('-outputpath', '--outputpath', type=str, default='./Results')
parser.add_argument('-env', '--environments', nargs='+', type=str, default=None)
parser.add_argument('-unhealthy', '--unhealthy', action='store_true')

args = parser.parse_args()

vip = args.vip
username = args.username
domain = args.domain
clustername = args.clustername
clusterlist = args.clusters
mcm = args.mcm
useApiKey = args.useApiKey
password = args.password
noprompt = args.noprompt
mfacode = args.mfacode
emailmfacode = args.emailmfacode
outputpath = args.outputpath
environments = args.environments
unhealthy = args.unhealthy

# environments that are registered through a Cohesity agent. Use -env to override.
AGENT_ENVIRONMENTS = ['kPhysical', 'kPhysicalFiles', 'kSQL', 'kOracle', 'kExchange', 'kAD',
                      'kSybase', 'kIbmDb2', 'kUDA']
if environments is not None:
    AGENT_ENVIRONMENTS = environments

# gather server list
def gatherList(param=None, filename=None, name='items', required=True):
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

# get list of clusters
clusternames = gatherList(clustername, clusterlist, name='clusters', required=False)

# api call failed?
def apifailed(result):
    return result is None or result == 'error' or (isinstance(result, dict) and 'error' in result)

# safe string for csv
def clean(value):
    if value is None:
        return ''
    return str(value).replace('\n', ' ').replace('\r', ' ').strip()

#Date and Time
now = datetime.now()
datetimestring = now.strftime("%m/%d/%Y %I:%M %p")
dateString = now.strftime("%Y-%m-%d")

# authenticate
apiauth(vip=vip, username=username, domain=domain, password=password, useApiKey=useApiKey, helios=mcm, prompt=(not noprompt), mfaCode=mfacode, emailMfaCode=emailmfacode)


# exit if not authenticated
if apiconnected() is False:
    print('authentication failed')
    exit(1)

# end authentication =====================================================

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

# output file
if not os.path.exists(outputpath):
    os.makedirs(outputpath)
outfile = os.path.join(outputpath, 'agent_source_registrations-%s.csv' % dateString)

headings = ['Cluster Name', 'Cluster Version', 'Source Name', 'Source ID', 'Environment',
            'Registered Apps', 'OS / Host Type', 'Agent Version', 'Agent Upgradability',
            'Registration Status', 'Registration Error', 'Registered', 'Agent Upgrade Status',
            'Agent Health', 'Agent Port', 'Certificate Status', 'Certificate Expiry']
rows = []
errors = []

for clustername in clusternames:
    heliosCluster(clustername)
    print(clustername)

    if LAST_API_ERROR() != 'OK':
        errors.append([clustername, 'Unable to access cluster through Helios'])
        continue

    #Code starts here
    clusterinfo = api('get', 'cluster')
    if apifailed(clusterinfo):
        print('    error getting cluster info')
        errors.append([clustername, 'API Error'])
        continue
    clusterversion = clusterinfo.get('clusterSoftwareVersion')

    # registered sources
    regs = api('get', 'protectionSources/registrationInfo?includeApplicationsTreeInfo=false')
    if apifailed(regs):
        print('    error getting source registrations')
        errors.append([clustername, 'Error getting source registrations'])
        continue
    rootnodes = regs.get('rootNodes') or []

    # agent health / certificate details from the agent report, keyed by host
    hostreport = {}
    agentreport = api('get', 'reports/agents', quiet=True)
    if not apifailed(agentreport) and isinstance(agentreport, list):
        for a in agentreport:
            if a.get('hostIp') is not None:
                hostreport[a['hostIp'].lower()] = a

    count = 0
    for rootnode in rootnodes:
        source = rootnode.get('rootNode') or {}
        reginfo = rootnode.get('registrationInfo') or {}
        physical = source.get('physicalProtectionSource') or {}
        agents = physical.get('agents') or []
        env = source.get('environment')

        # agent based registrations only
        if env not in AGENT_ENVIRONMENTS and len(agents) == 0:
            continue

        sourcename = source.get('name')
        hostinfo = hostreport.get(str(sourcename).lower(), {})

        # applications registered on the host (SQL, Oracle, Exchange...)
        apps = []
        for app in reginfo.get('registeredAppsInfo') or []:
            appenv = app.get('environment')
            appstatus = app.get('authenticationStatus')
            if appenv is not None:
                apps.append('%s (%s)' % (appenv, str(appstatus).replace('k', '', 1)))

        # registration status and error
        regstatus = reginfo.get('authenticationStatus')
        regerror = reginfo.get('authenticationErrorMessage') or reginfo.get('refreshErrorMessage')
        regtime = reginfo.get('registrationTimeMsecs')
        registered = usecsToDateTime(regtime * 1000) if regtime else ''

        # os / host type
        ostype = physical.get('osName') or physical.get('hostType') or hostinfo.get('hostOsType')

        # certificate expiry
        certexpiryusecs = hostinfo.get('certificateExpiryTimeUsecs')
        certexpiry = usecsToDateTime(certexpiryusecs) if certexpiryusecs else ''

        # one row per agent (normally one). sources with no agent details still get a row
        agentlist = agents if len(agents) > 0 else [{}]
        for agent in agentlist:
            agentversion = agent.get('version') or hostinfo.get('version')
            upgradability = agent.get('upgradability') or hostinfo.get('upgradability')
            health = hostinfo.get('healthStatus')
            if unhealthy and regstatus in ['kFinished', 'kScheduled', 'kRefreshing', None] and health in [None, 'kHealthy']:
                continue
            rows.append([clustername, clusterversion, sourcename, source.get('id'), env,
                         '; '.join(apps), ostype, agentversion, upgradability,
                         regstatus, regerror, registered, agent.get('upgradeStatus'),
                         health, hostinfo.get('agentPort'), hostinfo.get('certificateStatus'), certexpiry])
            count += 1

    print('    %s agent based registrations' % count)

# write results
rows = sorted(rows, key=lambda r: (clean(r[0]).lower(), clean(r[2]).lower()))
f = codecs.open(outfile, 'w', 'utf-8')
writer = csv.writer(f, lineterminator='\n')
writer.writerow(headings)
for row in rows:
    writer.writerow([clean(c) for c in row])
for err in errors:
    errorrow = [''] * len(headings)
    errorrow[0] = err[0]
    errorrow[headings.index('Registration Error')] = err[1]
    writer.writerow(errorrow)
f.close()

# summary
print('\n%s agent based registrations across %s clusters' % (len(rows), len(clusternames) - len(errors)))
statuses = {}
versions = {}
for row in rows:
    status = row[headings.index('Registration Status')]
    version = row[headings.index('Agent Version')]
    statuses[status] = statuses.get(status, 0) + 1
    versions[version] = versions.get(version, 0) + 1
print('\nRegistration status:')
for s in sorted(statuses, key=lambda k: str(k)):
    print('    %-25s %s' % (s, statuses[s]))
print('\nAgent versions:')
for v in sorted(versions, key=lambda k: str(k)):
    print('    %-45s %s' % (v, versions[v]))
if len(errors) > 0:
    print('\nClusters with errors:')
    for err in errors:
        print('    %s: %s' % (err[0], err[1]))

print('\nOutput saved to %s\n' % outfile)
