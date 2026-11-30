#!/usr/bin/env python
"""Schedule Cluster Wide Storage Report (local cluster scheduler)

Creates, updates or deletes an email report schedule on a Cohesity cluster using the cluster's
local scheduler API (not Helios reporting):

    POST/PUT/GET/DELETE /irisservices/api/v1/public/scheduler

The cluster emails the report itself using the cluster's own SMTP settings, so this works on
clusters that are not connected to Helios.

API: https://developers.cohesity.com/v1-cluster-7.5/reference/createschedulerjob
"""

### import pyhesity wrapper module
from pyhesity import *
import json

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
parser.add_argument('-sn', '--schedulename', type=str, required=True)
parser.add_argument('-rt', '--reporttype', type=str, default=None)
parser.add_argument('-rr', '--recipient', action='append', type=str, default=None)
parser.add_argument('-es', '--emailsubject', type=str, default=None)
parser.add_argument('-dow', '--daysofweek', nargs='+', type=int, default=[1])
parser.add_argument('-hr', '--hour', type=int, default=9)
parser.add_argument('-tz', '--timezone', type=str, default='America/New_York')
parser.add_argument('-ld', '--lastndays', type=int, default=7)
parser.add_argument('-of', '--outputformat', type=str, default='html')
parser.add_argument('-once', '--sendonce', action='store_true')
parser.add_argument('-dryrun', '--dryrun', action='store_true')
parser.add_argument('-delete', '--delete', action='store_true')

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
schedulename = args.schedulename
reporttype = args.reporttype
recipients = args.recipient
emailsubject = args.emailsubject
daysofweek = args.daysofweek
hour = args.hour
timezone = args.timezone
lastndays = args.lastndays
outputformat = args.outputformat
sendonce = args.sendonce
dryrun = args.dryrun
delete = args.delete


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

# validate parameters
if delete is False:
    if reporttype is None:
        print('-rt/--reporttype is required (the report type value the cluster UI sends for Cluster Wide Storage)')
        exit(1)
    if recipients is None:
        print('-rr/--recipient is required')
        exit(1)
    # allow comma separated recipients as well as repeated -rr
    emaillist = [r.strip() for item in recipients for r in item.split(',') if r.strip() != '']
    if len(emaillist) == 0:
        print('no email addresses specified')
        exit(1)
    for d in daysofweek:
        if d < 0 or d > 6:
            print('-dow values must be 0-6')
            exit(1)
    if hour < 0 or hour > 23:
        print('-hr must be 0-23')
        exit(1)

# authentication =========================================================
apiauth(vip=vip, username=username, domain=domain, password=password, useApiKey=useApiKey, helios=mcm, prompt=(not noprompt), mfaCode=mfacode, emailMfaCode=emailmfacode)

# exit if not authenticated
if apiconnected() is False:
    print('authentication failed')
    exit(1)

# end authentication =====================================================

# get clusters
if len(clusternames) > 0:
    heliosmode = True
elif mcm or 'helios' in vip.lower():
    heliosmode = True
    clusters = api('get', 'cluster-mgmt/info', mcmv2=True)
    clusters = clusters['cohesityClusters']
    clusters = [c for c in clusters if c['isConnectedToHelios'] is True]
    clusternames = sorted([c['clusterName'] for c in clusters], key=lambda x: x.lower())
else:
    # connected directly to a cluster (including clusters not connected to Helios)
    heliosmode = False
    thiscluster = api('get', 'cluster')
    clusternames = [thiscluster['name']]

# scheduler job body
body = None
if delete is False:
    report = {
        'parameters': {
            'lastNDays': lastndays,
            'timezone': timezone
        },
        'type': reporttype,
        'outputFormat': outputformat
    }
    if emailsubject is not None:
        report['subjectLine'] = emailsubject
    body = {
        'name': schedulename,
        'enableRecurringEmail': (sendonce is False),
        'scheduleJobParameters': {
            'reportJobParameter': {
                'receiverEmails': emaillist,
                'reports': [report]
            }
        },
        'schedules': [{'day': d, 'hour': hour, 'timezone': timezone} for d in daysofweek],
        'type': 'kSCHEDULER_JOB_REPORT'
    }

for clustername in clusternames:
    if heliosmode is True:
        heliosCluster(clustername)
        if LAST_API_ERROR() != 'OK':
            print('%s: unable to connect' % clustername)
            continue
    print('%s' % clustername)

    # look for an existing schedule with the same name
    existing = api('get', 'scheduler')
    jobs = []
    if isinstance(existing, dict):
        jobs = existing.get('schedulerJobs', []) or []
    job = [j for j in jobs if j.get('name') == schedulename]
    job = job[0] if len(job) > 0 else None

    if delete is True:
        if job is None:
            print('    schedule not found: %s' % schedulename)
            continue
        if dryrun is True:
            print('    dry run: would delete schedule %s (id %s)' % (schedulename, job['id']))
            continue
        api('delete', 'scheduler', [job['id']])
        if LAST_API_ERROR() != 'OK':
            print('    delete failed: %s' % LAST_API_ERROR())
        else:
            print('    deleted schedule: %s' % schedulename)
        continue

    thisbody = dict(body)
    if job is not None:
        thisbody['id'] = job['id']
        action = 'update'
        print('    schedule exists, updating: %s' % schedulename)
    else:
        action = 'create'
        print('    new schedule, creating: %s' % schedulename)

    if dryrun is True:
        print('    dry run: would %s with body:' % action)
        print(json.dumps(thisbody, indent=4))
        continue

    if job is not None:
        result = api('put', 'scheduler', thisbody)
    else:
        result = api('post', 'scheduler', thisbody)
    if LAST_API_ERROR() != 'OK':
        print('    %s failed: %s' % (action, LAST_API_ERROR()))
    else:
        print('    schedule %sd' % action)
