#!/usr/bin/env python

from pyhesity import *
import argparse
import codecs
import os
from datetime import datetime, timedelta

parser = argparse.ArgumentParser()
parser.add_argument('-v', '--vip', type=str, default='helios.cohesity.com')
parser.add_argument('-u', '--username', type=str, default='helios')
parser.add_argument('-i', '--useApiKey', action='store_true')
parser.add_argument('-mcm', '--mcm', action='store_true')
parser.add_argument('-np', '--noprompt', action='store_true')
parser.add_argument('-m', '--mfacode', type=str, default=None)
parser.add_argument('-e', '--emailmfacode', action='store_true')
parser.add_argument('-c', '--clustername', nargs='+', type=str, default=None)
parser.add_argument('-cl', '--clusters', type=str)

args = parser.parse_args()

vip = args.vip
username = args.username
mcm = args.mcm
useApiKey = args.useApiKey
noprompt = args.noprompt
mfacode = args.mfacode
emailmfacode = args.emailmfacode
clustername = args.clustername
clusterlist = args.clusters

# authentication =========================================================
apiauth(vip=vip, username=username, useApiKey=useApiKey, helios=mcm, prompt=(not noprompt), mfaCode=mfacode, emailMfaCode=emailmfacode)

# exit if not authenticated
if apiconnected() is False:
    print('authentication failed')
    exit(1)

# end authentication =====================================================

#Date and Time
now = datetime.now()
datetimestring = now.strftime("%m/%d/%Y %I:%M %p")
dateString = now.strftime("%Y-%m-%d")

# gather server list
def gatherList(param=None, filename=None, name='items'):
    items = []
    if param is not None:
        for item in param:
            items.append(item)
    if filename is not None:
        f = open(filename, 'r')
        items += [s.strip() for s in f.readlines() if s.strip() != '']
        f.close()
    return items

def format_duration(usecs):
    # Convert microseconds to a timedelta object
    duration = timedelta(microseconds=usecs)
    
    # Extract total days and remaining seconds (microseconds are handled internally)
    days = duration.days
    # Calculate total hours from remaining seconds
    total_seconds = duration.seconds
    hours, remainder = divmod(total_seconds, 3600)
    # Calculate remaining minutes
    minutes, seconds = divmod(remainder, 60)
    
    # Format the output string as days:hours:min
    # Note: Seconds are ignored as per the request, but can be included if needed.
    return f"{days} days: {hours} hours: {minutes} minutes"

# Combine list of clusters
clusternames = gatherList(clustername, clusterlist, name='clusters')

#Apps File
if(clusterlist is not None):
    listname = os.path.splitext(os.path.basename(clusterlist))[0]
    appsfile = 'nosql-app-status-%s-%s.csv' % (listname,dateString)
else:
    appsfile = 'nosql-app-status-%s.csv' % dateString
af = codecs.open(appsfile, 'w', 'utf-8')
af.write('Cluster,App Name,Version,Installed,State,Duration,Health Status,Health Detail\n')
appsreport = []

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

    print(cluster)

    #Connect to Cluster
    heliosCluster (cluster)

    #Cluster Info
    clusterinfo = api('get', 'cluster')
    if clusterinfo is None:
        print("API Error for", cluster, "...skipping")
        continue

    #Get Apps
    installstate = "Not Installed"
    appsmode = api('get', 'cluster/appSettings')
    if appsmode['marketplaceAppsMode'] == 'kDisabled':
        print('Apps Disabled')
        appsreport.append(str('%s,%s,,,,,,' % (clusterinfo['name'],'Apps Disabled')))
        continue

    #Filter for NoSQL App and get details    
    if appsmode['marketplaceAppsMode'] == 'kBareMetal':
        apps = api('get', 'apps')
        nosqlapp = [a for a in apps if a['metadata'] and (a['metadata']['name'] == 'NoSQL and Hadoop Service' or a['metadata']['name'] == 'NoSQL & Hadoop Service')]

        for nsapp in nosqlapp:
            if 'installState' in nsapp:
                installstate = nsapp['installState']

        #Get NoSQL App Instances
        appinstances = api('get', 'appInstances')
        runningapps = [i for i in appinstances if (i['appName'] == 'NoSQL and Hadoop Service' or i['appName'] == 'NoSQL & Hadoop Service') and i['state'] != 'kTerminated']
        totalinstances = len(runningapps)
        if totalinstances > 0:
            for runningapp in runningapps:
                appname = runningapp['appName']
                appversion = runningapp['devVersion']
                appstate = runningapp['state']
                healthstatus = runningapp['healthStatus']
                healthDetail = runningapp['healthDetail']
                appuptime = runningapp['durationUsecs']
                formatted_uptime = format_duration(appuptime)
                appsreport.append(str('%s,%s,%s,%s,%s,%s,%s,%s' % (clusterinfo['name'],appname,appversion,installstate,appstate,formatted_uptime,healthstatus,healthDetail)))
                if healthstatus != 'kHealthy':
                    print('%s,%s,%s' % (appname,healthstatus,healthDetail))
        else:
            appname = "NoSQL and Hadoop Service"
            print('%s,%s,%s' % (appname,installstate,'Not Running'))
            appsreport.append(str('%s,%s,,%s,%s,,,' % (clusterinfo['name'],appname,installstate,'Not Running')))

#write Apps to report
for app in sorted(appsreport):
    af.write ('%s\n' % app)
af.close()
print('\nApps Output saved to %s\n' % appsfile)
