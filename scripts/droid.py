import os
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, "scripts")
from flow import run_flow
url = [u.strip() for u in open('urls.txt') if u.strip()][0]
tag = os.environ['TAG']
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://localhost:9222')
    ctx = b.contexts[0]
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    run_flow(page, tag, 'out', url)
