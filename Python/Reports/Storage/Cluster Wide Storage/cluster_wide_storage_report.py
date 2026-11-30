#!/usr/bin/env python
"""Cluster Wide Storage Report

Runs the cluster wide storage report (the same data behind Reports > Cluster Wide Storage in the
cluster UI) for one or more clusters and builds an HTML report styled like the cluster UI:
capacity / used / reduction / growth statistics plus a storage used line chart.
The HTML can be emailed as the body of the message. CSV output is optional.

The line chart requires matplotlib (pip install matplotlib). Without it the report is still
generated, just without the chart.

API: GET /irisservices/api/v1/reports/cluster/storage?startTimeMsecs=...&endTimeMsecs=...
"""

### import pyhesity wrapper module
from pyhesity import *
from datetime import datetime, timedelta
import base64
import codecs
import io
import math
import os
import pathlib
import html
import smtplib
import webbrowser
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart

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
parser.add_argument('-starttime', '--starttime', type=str, default=None)
parser.add_argument('-endtime', '--endtime', type=str, default=None)
parser.add_argument('-db', '--dayback', type=int, default=None)
parser.add_argument('-outputpath', '--outputpath', type=str, default='./Results')
parser.add_argument('-csv', '--csv', action='store_true')
parser.add_argument('-s', '--show', action='store_true')
parser.add_argument('-smtp', '--smtpserver', type=str, default=None)
parser.add_argument('-sp', '--smtpport', type=int, default=25)
parser.add_argument('-t', '--sendto', action='append', type=str, default=None)
parser.add_argument('-f', '--sendfrom', type=str, default=None)
parser.add_argument('-su', '--smtpuser', type=str, default=None)
parser.add_argument('-spw', '--smtppassword', type=str, default=None)
parser.add_argument('-tls', '--starttls', action='store_true')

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
starttime = args.starttime
endtime = args.endtime
dayback = args.dayback
outputpath = args.outputpath
writecsv = args.csv
show = args.show
smtpserver = args.smtpserver
smtpport = args.smtpport
sendto = args.sendto
sendfrom = args.sendfrom
smtpuser = args.smtpuser
smtppassword = args.smtppassword
starttls = args.starttls

# matplotlib is optional (only needed for the chart)
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    haschart = True
except ImportError:
    haschart = False
    print('matplotlib not found - the report will be generated without the chart (pip install matplotlib)')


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

# -c all means all clusters connected to Helios (same as leaving -c off)
if len(clusternames) == 1 and clusternames[0].lower() == 'all':
    clusternames = []


# parse a user supplied date/time into a local datetime
# date only values (no time) are treated as start of day, or end of day when isEnd=True
def parseTime(value, isEnd=False):
    formats = [('%Y-%m-%d %H:%M:%S', True), ('%Y-%m-%d %H:%M', True), ('%Y-%m-%d', False),
               ('%m/%d/%Y %H:%M:%S', True), ('%m/%d/%Y %H:%M', True), ('%m/%d/%Y', False)]
    for fmt, hasTime in formats:
        try:
            dt = datetime.strptime(value.strip(), fmt)
        except ValueError:
            continue
        if hasTime is False and isEnd is True:
            dt = dt.replace(hour=23, minute=59, second=59, microsecond=999000)
        return dt
    print('invalid date/time: %s (use YYYY-MM-DD, YYYY-MM-DD HH:MM, MM/DD/YYYY or MM/DD/YYYY HH:MM)' % value)
    exit(1)


# local datetime -> epoch milliseconds
def toMsecs(dt):
    return int(dt.timestamp() * 1000)


# epoch milliseconds -> local datetime
def fromMsecs(msecs):
    return datetime.fromtimestamp(msecs / 1000)


# bytes -> GiB / TiB (numeric, used for csv)
def toGiB(b):
    return round(float(b) / (1024 ** 3), 2)


def toTiB(b):
    return round(float(b) / (1024 ** 4), 2)


# bytes -> display string with automatic unit, like the cluster UI (e.g. 16.3 TiB)
def fmtBytes(b, decimals=1):
    if b is None or b == '':
        return 'N/A'
    b = float(b)
    for unit, size in (('TiB', 1024 ** 4), ('GiB', 1024 ** 3), ('MiB', 1024 ** 2), ('KiB', 1024)):
        if abs(b) >= size:
            return '%s %s' % (format(b / size, ',.%df' % decimals), unit)
    return '%d B' % b


# email options: server, sender and at least one recipient are all required to send
sendemail = False
if smtpserver is not None or sendto is not None or sendfrom is not None:
    if smtpserver is None or sendto is None or sendfrom is None:
        print('to send email, -smtp/--smtpserver, -t/--sendto and -f/--sendfrom are all required')
        exit(1)
    # allow comma separated recipients as well as repeated -t
    sendto = [r.strip() for item in sendto for r in item.split(',') if r.strip() != '']
    sendemail = True

# time range (defaults to the last 7 days)
now = datetime.now()
if dayback is not None:
    # -db: end of today and start of the day dayback days ago (same range the cluster UI requests)
    if dayback < 1:
        print('-db/--dayback must be 1 or greater')
        exit(1)
    if starttime is not None or endtime is not None:
        print('-db/--dayback specified: ignoring -starttime and -endtime')
    enddt = now.replace(hour=23, minute=59, second=59, microsecond=999000)
    startdt = (now - timedelta(days=dayback)).replace(hour=0, minute=0, second=0, microsecond=0)
else:
    if endtime is not None:
        enddt = parseTime(endtime, isEnd=True)
    else:
        enddt = now
    if starttime is not None:
        startdt = parseTime(starttime)
    else:
        startdt = (enddt - timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)

if startdt >= enddt:
    print('-starttime must be earlier than -endtime')
    exit(1)

startTimeMsecs = toMsecs(startdt)
endTimeMsecs = toMsecs(enddt)

# date and time
datetimestring = now.strftime("%m/%d/%Y %I:%M %p")
dateString = now.strftime("%Y-%m-%d")

# authenticate
apiauth(vip=vip, username=username, domain=domain, password=password, useApiKey=useApiKey, helios=mcm, prompt=(not noprompt), mfaCode=mfacode, emailMfaCode=emailmfacode)


# exit if not authenticated
if apiconnected() is False:
    print('authentication failed')
    exit(1)

# end authentication =====================================================

# output files
if not os.path.exists(outputpath):
    os.makedirs(outputpath)
htmlfile = os.path.join(outputpath, 'cluster_wide_storage_report-%s.html' % dateString)
csvfile = os.path.join(outputpath, 'cluster_wide_storage_report-%s.csv' % dateString)

summaryrows = []    # one dict per cluster
dailyrows = {}      # cluster name -> list of (date, logical bytes, physical bytes, ratio)

print('\nReport range: %s -> %s' % (startdt.strftime('%Y-%m-%d %H:%M:%S'), enddt.strftime('%Y-%m-%d %H:%M:%S')))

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
    # connected directly to a cluster
    heliosmode = False
    thiscluster = api('get', 'cluster')
    clusternames = [thiscluster['name']]

for clustername in clusternames:
    if heliosmode is True:
        heliosCluster(clustername)
        if LAST_API_ERROR() != 'OK':
            print('%s: unable to connect' % clustername)
            continue
    print('%s' % clustername)

    report = api('get', '/reports/cluster/storage?startTimeMsecs=%s&endTimeMsecs=%s' % (startTimeMsecs, endTimeMsecs))
    if report is None or not isinstance(report, dict):
        print('    no report data returned')
        continue

    logical = report.get('logicalUsageBytes', []) or []
    physical = report.get('physicalUsageBytes', []) or []
    ratios = report.get('dataReductionRatio', []) or []

    # daily rows: one value per day, the last value is the report end date
    dailyrows[clustername] = []
    points = max(len(logical), len(physical), len(ratios))
    for i in range(points):
        day = enddt.date() - timedelta(days=(points - 1 - i))
        dailyrows[clustername].append((
            day,
            logical[i] if i < len(logical) else '',
            physical[i] if i < len(physical) else '',
            round(ratios[i], 2) if i < len(ratios) else ''))

    # date the cluster is projected to exceed 80% utilization
    pctdate = report.get('pctDateMsecs', None)
    try:
        if pctdate:
            dt = fromMsecs(pctdate)
            exceeddate = '%s %d, %d %d:%02d%s' % (dt.strftime('%b'), dt.day, dt.year, (dt.hour % 12) or 12, dt.minute, 'am' if dt.hour < 12 else 'pm')
            exceedcsv = dt.strftime('%Y-%m-%d')
        else:
            exceeddate = exceedcsv = 'N/A'
    except (ValueError, OverflowError, OSError):
        exceeddate = exceedcsv = 'beyond supported date range'

    usedpct = report.get('usedPct', None)
    summaryrows.append({
        'cluster': clustername,
        'capacity': report.get('physicalCapacityBytes', 0),
        'minusable': report.get('minUsablePhysicalCapacityBytes', 0),
        'usedpct': round(usedpct, 2) if usedpct is not None else '',
        'growth': report.get('avgDailyGrowthRate', 0),
        'exceeddate': exceeddate,
        'exceedcsv': exceedcsv,
        'logical': logical[-1] if len(logical) > 0 else '',
        'physical': physical[-1] if len(physical) > 0 else '',
        'ratio': round(ratios[-1], 2) if len(ratios) > 0 else ''})

    r = summaryrows[-1]
    print('    used: %s / %s (%s%%)  reduction: %sx  daily growth: %s' % (
        fmtBytes(r['physical']), fmtBytes(r['capacity']), r['usedpct'],
        r['ratio'] if r['ratio'] != '' else 'N/A', fmtBytes(r['growth'])))

if len(summaryrows) == 0:
    print('\nno report data collected')
    exit(1)

# colors (match the cluster UI)
BG = '#10293a'
FG = '#ffffff'
MUTED = '#7f93a1'
RULE = '#2f4859'
LINE = '#ffbb55'
GRID = '#9fb0bc'


# render the storage used line chart as a png (returns bytes, or None if matplotlib is not available)
def makeChart(rows):
    if haschart is False:
        return None
    vals = [row[2] for row in rows if row[2] != '']
    labels = [row[0].strftime('%b %d') for row in rows if row[2] != '']
    if len(vals) == 0:
        return None
    for unit, size in (('TiB', 1024 ** 4), ('GiB', 1024 ** 3), ('MiB', 1024 ** 2), ('KiB', 1024), ('B', 1)):
        if max(vals) >= size:
            break
    vals = [v / float(size) for v in vals]
    # pick a "nice" step so there are 4 gridline bands
    raw = max(vals) / 4.0
    magnitude = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    step = magnitude
    for mult in (1, 2, 2.5, 5, 10):
        step = mult * magnitude
        if step * 4 >= max(vals):
            break
    fig, ax = plt.subplots(figsize=(10, 3.2), dpi=150)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    xs = list(range(len(vals)))
    ax.plot(xs, vals, color=LINE, marker='o', markersize=5, linewidth=1.5, label='Physical Use')
    ax.set_xlim(-0.5, len(vals) - 0.5)
    ax.set_ylim(0, step * 4)
    ax.set_yticks([step * k for k in range(1, 5)])
    ax.set_yticklabels([])
    ax.tick_params(axis='y', length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for k in range(1, 5):
        ax.text(0.004, step * k, ('%g\n%s' % (step * k, unit)), transform=ax.get_yaxis_transform(),
                va='top', ha='left', color=MUTED, fontsize=7, linespacing=0.9)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, color=MUTED, fontsize=8)
    ax.tick_params(axis='x', length=0, pad=8)
    for spine in ax.spines.values():
        spine.set_color(GRID)
        spine.set_linewidth(0.8)
    ax.legend(loc='lower left', bbox_to_anchor=(0.0, 1.03), frameon=False, labelcolor=MUTED, fontsize=8, handlelength=1.2)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.12)
    buf = io.BytesIO()
    fig.savefig(buf, format='png', facecolor=BG)
    plt.close(fig)
    return buf.getvalue()


charts = {}
for cname in dailyrows:
    charts[cname] = makeChart(dailyrows[cname])


# build html (tables and inline styles only so it renders in email clients)
def esc(value):
    return html.escape(str(value))


labelstyle = 'padding:10px 0;color:%s;font-size:14px;border-bottom:1px solid %s;vertical-align:top;' % (MUTED, RULE)
valuestyle = 'padding:10px 0;color:%s;font-size:14px;font-weight:600;border-bottom:1px solid %s;vertical-align:top;' % (FG, RULE)
sublabel = '<br/><span style="font-size:10px;">%s</span>'


def statRow(l1, v1, l2, v2, sub1=None, sub2=None, last=False):
    ls = labelstyle.replace('border-bottom:1px solid %s;' % RULE, '') if last else labelstyle
    vs = valuestyle.replace('border-bottom:1px solid %s;' % RULE, '') if last else valuestyle
    return ('<tr><td style="%s" width="25%%">%s%s</td><td style="%s" width="25%%">%s</td><td width="30" style="width:30px;"></td>'
            '<td style="%s" width="22%%">%s%s</td><td style="%s">%s</td></tr>\n') % (
        ls, esc(l1), (sublabel % esc(sub1)) if sub1 else '', vs, esc(v1),
        ls, esc(l2), (sublabel % esc(sub2)) if sub2 else '', vs, esc(v2))


# imgsrc: cluster name -> src for the chart image (data uri for the file, cid for email)
def buildHtml(imgsrc):
    h = '<html><body style="margin:0;padding:0;background-color:%s;">\n' % BG
    h += '<table width="100%%" cellpadding="0" cellspacing="0" border="0" bgcolor="%s" style="background-color:%s;font-family:Segoe UI,Helvetica,Arial,sans-serif;color:%s;"><tr><td align="center" style="padding:28px 20px;">\n' % (BG, BG, FG)
    h += '<table width="1000" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:1000px;">\n<tr><td>\n'
    h += '<div style="font-size:24px;color:%s;margin:0 0 14px 0;">Cluster Wide Storage</div>\n' % FG
    h += '<div style="font-size:13px;font-weight:600;color:%s;margin:0 0 4px 0;">This report provides Cluster storage statistics that are useful for administrators to plan out disk space utilization.</div>\n' % FG
    h += '<div style="font-size:12px;color:%s;margin:0 0 26px 0;">Report range: %s to %s &nbsp;|&nbsp; Generated: %s</div>\n' % (
        MUTED, esc(startdt.strftime('%Y-%m-%d %H:%M')), esc(enddt.strftime('%Y-%m-%d %H:%M')), esc(datetimestring))
    first = True
    for r in summaryrows:
        cname = r['cluster']
        rows = dailyrows.get(cname, [])
        h += '<div style="font-size:18px;font-weight:600;color:%s;margin:%s 0 14px 0;%s">%s</div>\n' % (
            LINE, '0' if first else '40px', '' if first else 'border-top:1px solid %s;padding-top:28px;' % RULE, esc(cname))
        first = False
        h += '<table width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:collapse;">\n'
        h += statRow('Cluster Storage Capacity', '%s / %s' % (fmtBytes(r['capacity']), fmtBytes(r['minusable'])),
                     'Daily Growth Rate', fmtBytes(r['growth']), sub1='Raw / Minimum Usable', sub2='%d Day Running Average' % len(rows))
        h += statRow('Cluster Storage Used', fmtBytes(r['physical']), 'Utilization Ratio',
                     '%s%%' % r['usedpct'] if r['usedpct'] != '' else 'N/A')
        h += statRow('Storage Reduction', '%sx' % r['ratio'] if r['ratio'] != '' else 'N/A',
                     'Date to Exceed 80% Utilization', r['exceeddate'], last=True)
        h += '</table>\n'
        h += '<div style="font-size:20px;color:%s;margin:30px 0 14px 0;">Cluster Storage Used Over %d Days</div>\n' % (FG, len(rows))
        if imgsrc.get(cname):
            h += '<img src="%s" alt="Cluster Storage Used Over %d Days" width="1000" style="display:block;width:100%%;max-width:1000px;height:auto;border:0;"/>\n' % (imgsrc[cname], len(rows))
        h += '<table width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;border-collapse:collapse;margin-top:18px;">\n<tr>'
        for col in ['Date', 'Logical Usage', 'Physical Usage', 'Data Reduction']:
            h += '<td style="padding:6px 0;color:%s;font-size:12px;border-bottom:1px solid %s;">%s</td>' % (MUTED, RULE, esc(col))
        h += '</tr>\n'
        for d, l, p, ratio in rows:
            h += '<tr><td style="padding:6px 0;color:%s;font-size:13px;border-bottom:1px solid %s;">%s</td>' % (FG, RULE, esc(d.strftime('%b %d, %Y')))
            h += '<td style="padding:6px 0;color:%s;font-size:13px;border-bottom:1px solid %s;">%s</td>' % (FG, RULE, esc(fmtBytes(l, 2)))
            h += '<td style="padding:6px 0;color:%s;font-size:13px;border-bottom:1px solid %s;">%s</td>' % (FG, RULE, esc(fmtBytes(p, 2)))
            h += '<td style="padding:6px 0;color:%s;font-size:13px;border-bottom:1px solid %s;">%s</td></tr>\n' % (FG, RULE, esc('%sx' % ratio if ratio != '' else 'N/A'))
        h += '</table>\n'
    h += '</td></tr></table>\n</td></tr></table>\n</body></html>\n'
    return h


# html file: chart embedded as a data uri
fileimages = {}
for cname in charts:
    if charts[cname] is not None:
        fileimages[cname] = 'data:image/png;base64,' + base64.b64encode(charts[cname]).decode('ascii')
htmltext = buildHtml(fileimages)
f = codecs.open(htmlfile, 'w', 'utf-8')
f.write(htmltext)
f.close()

# optional csv output
#   more than one cluster: one row per cluster with the most recent consumption
#   a single cluster: one row per day for the whole range
if writecsv:
    csvout = codecs.open(csvfile, 'w', 'utf-8')
    if len(summaryrows) > 1:
        csvout.write('Cluster,Start,End,Physical Capacity (TiB),Min Usable Physical Capacity (TiB),Used %,Avg Daily Growth (GiB),Date to Exceed 80% Utilization,Latest Logical Usage (GiB),Latest Physical Usage (GiB),Latest Data Reduction Ratio\n')
        for r in summaryrows:
            csvout.write('%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s\n' % (
                r['cluster'], startdt.strftime('%Y-%m-%d %H:%M'), enddt.strftime('%Y-%m-%d %H:%M'), toTiB(r['capacity']), toTiB(r['minusable']),
                r['usedpct'], toGiB(r['growth']), r['exceedcsv'], toGiB(r['logical']) if r['logical'] != '' else '',
                toGiB(r['physical']) if r['physical'] != '' else '', r['ratio']))
    else:
        csvout.write('Cluster,Date,Logical Usage (GiB),Physical Usage (GiB),Data Reduction Ratio\n')
        for cname in dailyrows:
            for d, l, p, ratio in dailyrows[cname]:
                csvout.write('%s,%s,%s,%s,%s\n' % (cname, d.strftime('%Y-%m-%d'), toGiB(l) if l != '' else '', toGiB(p) if p != '' else '', ratio))
    csvout.close()

print('\nOutput written to:')
print('    %s' % htmlfile)
if writecsv:
    print('    %s' % csvfile)

# open the html report in the default web browser
if show:
    webbrowser.open(pathlib.Path(htmlfile).resolve().as_uri())

# email the report with the html as the message body (chart sent as an inline image)
if sendemail:
    cids = {}
    emailimages = []
    for i, cname in enumerate(charts):
        if charts[cname] is not None:
            cids[cname] = 'cid:chart%d' % i
            img = MIMEImage(charts[cname], 'png')
            img.add_header('Content-ID', '<chart%d>' % i)
            img.add_header('Content-Disposition', 'inline', filename='chart%d.png' % i)
            emailimages.append(img)
    msg = MIMEMultipart('related')
    msg['Subject'] = 'Cluster Wide Storage Report - %s' % dateString
    msg['From'] = sendfrom
    msg['To'] = ', '.join(sendto)
    body = MIMEMultipart('alternative')
    body.attach(MIMEText('This report requires an HTML capable email client.', 'plain'))
    body.attach(MIMEText(buildHtml(cids), 'html'))
    msg.attach(body)
    for img in emailimages:
        msg.attach(img)
    try:
        server = smtplib.SMTP(smtpserver, smtpport, timeout=60)
        if starttls:
            server.starttls()
        if smtpuser is not None:
            server.login(smtpuser, smtppassword)
        server.sendmail(sendfrom, sendto, msg.as_string())
        server.quit()
        print('\nEmail sent to: %s' % ', '.join(sendto))
    except Exception as e:
        print('\nunable to send email: %s' % e)
        exit(1)
print('')
