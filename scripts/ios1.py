import json, subprocess, time, os
def sh(*a): return subprocess.run(a, capture_output=True, text=True)
d = json.loads(sh('xcrun','simctl','list','devices','available','-j').stdout)['devices']
dev = None
for rt, ds in sorted(d.items(), reverse=True):
    if 'iOS' not in rt: continue
    for x in ds:
        if x['name'].startswith('iPhone'):
            dev = x; break
    if dev: break
print('DEVICE', dev, flush=True)
u = dev['udid']; base = [l.strip() for l in open('urls.txt') if l.strip()][0]
print(sh('xcrun','simctl','boot',u).stderr, flush=True)
sh('xcrun','simctl','bootstatus',u,'-b')
rec = subprocess.Popen(['xcrun','simctl','io',u,'recordVideo','--codec','h264','--force','out/ios.mp4'])
time.sleep(2)
for i, p in enumerate(['', '#/games', '#/basra', '#/domino', '#/trix', '#/tarneeb', '#/hand', '#/tawla', '#/games/jackaroo', '#/games/ocho'], 1):
    sh('xcrun','simctl','openurl',u,base + '/' + p)
    time.sleep(10)
    sh('xcrun','simctl','io',u,'screenshot','out/ios-%02d.png' % i)
rec.send_signal(2); time.sleep(3)
