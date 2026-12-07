import os, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, 'scripts')
from flow2 import run_flow
url = [u.strip() for u in open('urls.txt') if u.strip()][0]
name = os.environ['DEV']
os.makedirs('out', exist_ok=True)
with sync_playwright() as p:
    d = p.devices[name]
    bt = p.webkit if ('iPhone' in name or 'iPad' in name) else p.chromium
    tag = ('webkit-' if bt is p.webkit else 'chromium-') + name.replace(' ', '_').replace('(', '').replace(')', '').replace('+', 'p')
    b = bt.launch()
    run_flow(b.new_context(**d).new_page(), tag, 'out', url)
    b.close()
