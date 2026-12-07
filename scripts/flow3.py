import json
# Arabic words as escapes: guest, start, understood, skip
GUEST = '\u0627\u0644\u0644\u0639\u0628 \u0643\u0636\u064a\u0641'
START = '\u0627\u0628\u062f\u0623 \u0627\u0644\u0644\u0639\u0628'
GOT = '\u0641\u0647\u0645\u062a'
SKIP = '\u062a\u062e\u0637\u064a'
SKIP2 = '\u0646\u062e\u0637\u064a'
GAMES = [('basra', 'list', 'basra'), ('domino', 'list', 'domino'), ('trix', 'list', 'trix'), ('tarneeb', 'list', 'tarneeb'), ('hand', 'list', 'hand'), ('tawla', 'list', 'tawla'), ('jackaroo', 'home', 'games/jackaroo'), ('rubaiya', 'home', 'RUBAIYA')]
CLICK_TXT = "(t)=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===t);if(b){b.click();return true}return false}"
CLICK_A = "(r)=>{const a=document.querySelector('a[href=\"#/'+r+'\"]');if(a){a.click();return true}return false}"
CLICK_HAS = "(k)=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.includes(k));if(b){b.click();return true}return false}"
CLICK_GO = "()=>{const b=document.querySelector('button.nr-go');if(b){b.click();return true}return false}"

def run_flow(page, tag, out, url):
    log = {'tag': tag, 'steps': [], 'console_errors': [], 'overflow': []}
    page.on('pageerror', lambda e: log['console_errors'].append(str(e)[:200]))
    page.on('console', lambda m: log['console_errors'].append(m.text[:200]) if m.type == 'error' else None)
    base = url.rstrip('/')
    def snap(name):
        try:
            page.screenshot(path='%s/%s-%s.png' % (out, tag, name), timeout=8000, animations='disabled')
        except Exception as e:
            log['steps'].append('screenshot %s failed: %s' % (name, str(e)[:100]))
    def wait(ms): page.wait_for_timeout(ms)
    def clickbtn(t):
        try:
            return page.evaluate(CLICK_TXT, t)
        except Exception:
            return False
    def overflow(name):
        try:
            r = page.evaluate('[document.documentElement.scrollWidth, window.innerWidth]')
            if r[0] > r[1] + 2: log['overflow'].append('%s: content %d > viewport %d' % (name, r[0], r[1]))
        except Exception:
            pass
    try:
        page.goto(base, wait_until='load', timeout=60000); wait(5000)
        snap('00-login'); overflow('login')
        log['steps'].append('guest: %s' % clickbtn(GUEST)); wait(2500)
        log['steps'].append('onboarding: %s' % clickbtn(START)); wait(3000)
        snap('01-home'); overflow('home')
    except Exception as e:
        log['steps'].append('setup error: %s' % str(e)[:150])
    for g, mode, key in GAMES:
        try:
            page.goto(base + ('/#/games' if mode == 'list' else '/#/'), wait_until='load')
            page.reload(wait_until='load'); wait(3500)
            if mode == 'home' and not key.startswith('games/'):
                ok = page.evaluate(CLICK_HAS, key)
            else:
                ok = page.evaluate(CLICK_A, key)
            wait(3000)
            snap('%s-1-lobby' % g); overflow(g + ' lobby')
            started = page.evaluate(CLICK_GO)
            wait(2500)
            snap('%s-2-after-start' % g)
            d = 0
            for _ in range(5):
                if clickbtn(SKIP) or clickbtn(SKIP2) or clickbtn(GOT):
                    d += 1; wait(1500)
            wait(4000)
            snap('%s-3-match' % g); overflow(g + ' match'); wait(10000)
            snap('%s-4-match-later' % g)
            log['steps'].append('%s: opened %s, start %s, tutorial dismissed %d' % (g, ok, started, d))
        except Exception as e:
            log['steps'].append('%s: FAILED %s' % (g, str(e)[:120]))
            snap('%s-error' % g)
    log['console_errors'] = list(dict.fromkeys(log['console_errors']))[:15]
    json.dump(log, open('%s/%s-log.json' % (out, tag), 'w'), indent=1)
