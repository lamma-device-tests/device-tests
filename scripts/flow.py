import re, json, time
GAMES = [('basra','basra'),('domino','domino'),('trix','trix'),('tarneeb','tarneeb'),('hand','hand'),('tawla','tawla'),('jackaroo','games/jackaroo'),('rubaiya','games/ocho')]

def run_flow(page, tag, out, url):
    log = {'tag': tag, 'steps': [], 'console_errors': [], 'overflow': []}
    page.on('pageerror', lambda e: log['console_errors'].append(str(e)[:200]))
    page.on('console', lambda m: log['console_errors'].append(m.text[:200]) if m.type == 'error' else None)
    def snap(name):
        try:
            page.screenshot(path='%s/%s-%s.png' % (out, tag, name))
        except Exception as e:
            log['steps'].append('screenshot %s failed: %s' % (name, str(e)[:100]))
    def wait(ms): page.wait_for_timeout(ms)
    def click_text(txt, timeout=3000):
        try:
            page.get_by_role('button', name=re.compile(txt)).first.click(timeout=timeout)
            return True
        except Exception:
            return False
    def overflow(name):
        try:
            r = page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
            if r[0] > r[1] + 2: log['overflow'].append('%s: content %d > viewport %d' % (name, r[0], r[1]))
        except Exception:
            pass
    try:
        page.goto(url, wait_until='load', timeout=60000); wait(5000)
        snap('00-login'); overflow('login')
        log['steps'].append('guest click: %s' % click_text('اللعب كضيف')); wait(2500)
        log['steps'].append('onboarding start: %s' % click_text('ابدأ اللعب')); wait(2500)
        snap('01-home'); overflow('home')
    except Exception as e:
        log['steps'].append('setup error: %s' % str(e)[:150])
    for g, route in GAMES:
        try:
            page.goto(url.rstrip('/') + '/#/games', wait_until='load'); page.reload(wait_until='load'); wait(3000)
            page.locator('a[href="#/%s"]' % route).first.click(timeout=5000); wait(2500)
            snap('%s-1-lobby' % g); overflow(g + ' lobby')
            s1 = click_text('ابدأ اللعب|ابدأ|العب|بدء'); wait(3000)
            snap('%s-2-after-start' % g)
            s2 = click_text('ابدأ اللعب|ابدأ|العب|بدء'); wait(8000)
            snap('%s-3-match' % g); overflow(g + ' match'); wait(10000)
            snap('%s-4-match-later' % g)
            log['steps'].append('%s: opened lobby, start clicks %s/%s' % (g, s1, s2))
        except Exception as e:
            log['steps'].append('%s: FAILED %s' % (g, str(e)[:120]))
            snap('%s-error' % g)
    log['console_errors'] = list(dict.fromkeys(log['console_errors']))[:15]
    json.dump(log, open('%s/%s-log.json' % (out, tag), 'w'), ensure_ascii=False, indent=1)
