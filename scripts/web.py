import os
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, "scripts")
from flow import run_flow
url = [u.strip() for u in open('urls.txt') if u.strip()][0]
DEVS = ['iPhone SE', 'iPhone 13', 'iPhone 15 Pro Max', 'iPad (gen 7)', 'iPad Pro 11', 'Pixel 5', 'Galaxy S9+', 'Galaxy Tab S4']
os.makedirs('out', exist_ok=True)
with sync_playwright() as p:
    for name in DEVS:
        d = p.devices.get(name)
        if not d:
            print('missing device', name); continue
        bt = p.webkit if ('iPhone' in name or 'iPad' in name) else p.chromium
        tag = ('webkit-' if bt is p.webkit else 'chromium-') + name.replace(' ', '_').replace('(', '').replace(')', '').replace('+', 'p')
        b = bt.launch()
        ctx = b.new_context(**d)
        run_flow(ctx.new_page(), tag, 'out', url)
        b.close()
