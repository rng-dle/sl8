# Colouring selected words inside one text box. Run against `wrangler dev`; exits non-zero on failure.
import json, random, sys, urllib.request
from playwright.sync_api import sync_playwright
B = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8787'
jar, IP, failed = {}, '10.9.%d.%d' % (random.randint(1, 250), random.randint(1, 250)), 0
def j(p, m='GET', b=None):
    r = urllib.request.Request(B + p, method=m, data=json.dumps(b or {}).encode() if m != 'GET' else None,
        headers={'content-type': 'application/json', 'cf-connecting-ip': IP, 'cookie': '; '.join(f'{k}={v}' for k, v in jar.items())})
    with urllib.request.urlopen(r) as res:
        for c in res.headers.get_all('set-cookie') or []:
            k, v = c.split(';')[0].split('=', 1); jar[k] = v
        return json.load(res)
def ok(c, n):
    global failed
    print(('ok   - ' if c else 'FAIL - ') + n); failed += not c
j('/api/signup', 'POST', {'email': 'col%d@example.com' % random.randint(1, 10**9), 'password': 'correcthorse'}); j('/api/me/onboarded', 'POST')
n = j('/api/notes', 'POST', {'title': 'colours'})['note']['id']
ID = '11111111-1111-4111-8111-111111111111'
j(f'/api/notes/{n}/ops', 'POST', {'ops': [{'put': {'id': ID, 'kind': 'text', 't': 1, 'x': 40, 'y': 80, 'w': 260, 's': 20, 'c': 'ink', 'text': 'hello brave new world, this is a long note that wraps'}}]})
try:
    j(f'/api/notes/{n}/ops', 'POST', {'ops': [{'put': {'id': ID, 'kind': 'text', 't': 2, 'x': 40, 'y': 80, 'w': 260, 's': 20, 'c': 'ink', 'text': 'x', 'runs': [[5, 2, 'red']]}}]}); refused = False
except urllib.error.HTTPError as e:
    refused = e.code == 400
ok(refused and json.dumps(j('/api/notes/' + n)['items']).count('"runs"') == 0, 'the server refuses malformed colour runs')
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 900, 'height': 700})
    ctx.add_cookies([{'name': k, 'value': v, 'url': B} for k, v in jar.items()])
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'{B}/note?id={n}'); pg.wait_for_timeout(1500)
    runs = lambda: pg.evaluate(f"items.get('{ID}').runs")
    def pick(c):
        if pg.evaluate("!!document.querySelector('.dock.ring') && !document.querySelector('.dock.open')"): pg.click('#fab'); pg.wait_for_timeout(500)
        pg.click(f'.swatch[data-c="{c}"]'); pg.wait_for_timeout(150)
    pg.evaluate(f"editText('{ID}')")
    ok(not pg.evaluate("document.querySelector('#swatches').hidden"), 'colour swatches show while typing in a box, even with the select tool')
    pg.evaluate("document.querySelector('.tb textarea').setSelectionRange(6, 11)")
    pick('red')
    ok(runs() == [[6, 11, 'red']] and pg.evaluate(f"items.get('{ID}').c") == 'ink', 'a selection gets its own colour, the box keeps its own: %s' % runs())
    ok(pg.evaluate("document.activeElement.matches('.tb textarea')") and pg.evaluate("[document.activeElement.selectionStart, document.activeElement.selectionEnd]") == [6, 11], 'the cursor and selection stay in the box')
    ok(pg.evaluate("document.querySelector('.tb').classList.contains('rich')") and pg.evaluate("document.querySelector('.tb-mirror span[style]').textContent") == 'brave', 'the coloured words are drawn')
    ok(pg.evaluate("getComputedStyle(document.querySelector('.tb-mirror span[style]')).color") != pg.evaluate("getComputedStyle(document.querySelector('.tb-mirror')).color"), 'in a different colour')
    h = pg.evaluate("[document.querySelector('.tb textarea').scrollHeight, document.querySelector('.tb-mirror').scrollHeight]")
    ok(abs(h[0] - h[1]) <= 2, 'the drawn copy wraps exactly like the editor: %s' % h)
    pg.evaluate("document.querySelector('.tb textarea').setSelectionRange(12, 15)")
    pick('blue')
    ok(runs() == [[6, 11, 'red'], [12, 15, 'blue']], 'a second selection gets another colour: %s' % runs())
    pg.evaluate("(() => { const t = document.querySelector('.tb textarea'); t.setSelectionRange(0, 0); })()")
    pg.keyboard.type('oh ')
    ok(runs() == [[9, 14, 'red'], [15, 18, 'blue']], 'typing before the words moves the colours with them: %s' % runs())
    pg.screenshot(path='/tmp/colors.png', clip={'x': 0, 'y': 40, 'width': 520, 'height': 220})
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(300)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(200)
    ok(runs() is None and pg.evaluate(f"items.get('{ID}').text").startswith('hello'), 'undo takes the edit back in one step: %s' % runs())
    pg.keyboard.press('Control+Shift+z'); pg.wait_for_timeout(1500)
    saved = [i for i in j('/api/notes/' + n)['items'] if i['id'] == ID][0]
    ok(saved.get('runs') == [[9, 14, 'red'], [15, 18, 'blue']], 'the colours are saved with the canvas: %s' % saved.get('runs'))
    pg.reload(); pg.wait_for_timeout(1500)
    ok(pg.evaluate("document.querySelector('.tb-mirror span[style]').textContent") == 'brave', 'and come back after a reload')
    pg.evaluate(f"editText('{ID}')"); pg.evaluate("document.querySelector('.tb textarea').setSelectionRange(2, 2)")
    pick('green')
    ok(runs() is None and pg.evaluate(f"items.get('{ID}').c") == 'green', 'a bare cursor recolours the whole box')
    ok(not errs, 'no script errors ' + str(errs))
    b.close()
sys.exit(1 if failed else 0)
