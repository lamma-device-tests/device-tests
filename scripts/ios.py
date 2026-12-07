import json, subprocess, re, time, os
def sh(*a): return subprocess.run(a, capture_output=True, text=True)
d = json.loads(sh('xcrun','simctl','list','devices','available','-j').stdout)['devices']
urls = [u.strip() for u in open('urls.txt') if u.strip()]
jobs = []
for rt, devs in sorted(d.items()):
    m = re.search(r'iOS-(\d+)-(\d+)', rt)
    if not m: continue
    ver = m.group(1) + '.' + m.group(2)
    iph = [x for x in devs if x['name'].startswith('iPhone')]
    ipd = [x for x in devs if x['name'].startswith('iPad')]
    def pick(lst, *keys):
        for k in keys:
            for x in lst:
                if k in x['name']: return x
        return None
    chosen = [pick(iph,'SE'), pick(iph,'iPhone 16','iPhone 15','iPhone 14'), pick(iph,'Pro Max'), pick(ipd,'iPad (','iPad Air'), pick(ipd,'iPad Pro 13','iPad Pro 12','iPad Pro 11')]
    seen = set()
    for x in chosen:
        if x and x['udid'] not in seen:
            seen.add(x['udid']); jobs.append((ver, x))
print('PLAN', [(v, x['name']) for v, x in jobs], flush=True)
os.makedirs('out', exist_ok=True)
for ver, x in jobs:
    tag = 'ios%s-%s' % (ver, re.sub(r'[^A-Za-z0-9]+','_', x['name']).strip('_'))
    u = x['udid']
    try:
        r = sh('xcrun','simctl','boot',u); print(tag, 'boot', r.returncode, r.stderr.strip(), flush=True)
        sh('xcrun','simctl','bootstatus',u,'-b')
        rec = subprocess.Popen(['xcrun','simctl','io',u,'recordVideo','--codec','h264','--force','out/%s.mp4' % tag])
        time.sleep(2)
        for i, url in enumerate(urls, 1):
            sh('xcrun','simctl','openurl',u,url)
            time.sleep(12)
            sh('xcrun','simctl','io',u,'screenshot','out/%s-%d.png' % (tag, i))
        rec.send_signal(2); time.sleep(3)
    except Exception as e:
        print(tag, 'ERR', e, flush=True)
    sh('xcrun','simctl','shutdown',u)
