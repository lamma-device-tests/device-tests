import os, sys, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, 'scripts')
from flow3 import run_flow
url = [u.strip() for u in open('urls.txt') if u.strip()][0]
tag = os.environ['TAG']
with sync_playwright() as p:
    b = None
    for i in range(12):
        try:
            b = p.chromium.connect_over_cdp('http://127.0.0.1:9222'); break
        except Exception as e:
            print('cdp retry', i, str(e)[:300], flush=True); time.sleep(5)
    if b is None: raise SystemExit('no cdp')
    ctx = b.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    run_flow(page, tag, 'out', url)
