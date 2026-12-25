# Reads the public "most helpful" list of Steam Community reviews for one game, politely, and keeps what is needed for counting.
# usage: python3 -I steam_reviews.py <folder> <pages> <filter: toprated|mostrecent...> <language>
import subprocess, sys, re, html, json, time, os
folder, pages, flt, lang = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
def get(url, out):
    for k in range(3):
        r = subprocess.run(['curl', '-sS', '-m', '50', '--compressed', '-o', out, '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.stdout == '200' and os.path.getsize(out) > 2000: return True
        time.sleep(4 * (k + 1))
    print('gave up', url[:90], r.stdout, r.stderr[:200]); return False
def strip(s):
    s = re.sub(r'<div class="date_posted">.*?</div>', '', s, flags=re.S)
    s = re.sub(r'<br\s*/?>', '\n', s); s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'[ \t]+', ' ', re.sub(r'\n\s*\n+', '\n', html.unescape(s))).strip()
out, seen = [], set()
url = f'https://steamcommunity.com/app/413150/reviews/?browsefilter={flt}&filterLanguage={lang}'
for p in range(1, pages + 1):
    f = f'{folder}/pages/{flt}_{lang}_{p:03d}.html'
    if not get(url, f): break
    s = open(f, encoding='utf8').read()
    cards = s.split('class="apphub_Card modalContentLink')[1:]
    new = 0
    for c in cards:
        link = re.search(r'data-modal-content-url="([^"]+)"', c).group(1)
        if link in seen: continue
        seen.add(link); new += 1
        num = lambda pat: int((re.search(pat, c) or [0, '0'])[1].replace(',', ''))
        text = re.search(r'<div class="apphub_CardTextContent">(.*?)</div>\s*</div>\s*</div>', c, re.S)
        body = text.group(1) if text else ''
        date = re.search(r'<div class="date_posted">(.*?)</div>', c, re.S)
        out.append({'rank': len(out) + 1, 'helpful': num(r'([\d,]+) (?:people|person) found this review helpful'), 'funny': num(r'([\d,]+) (?:people|person) found this review funny'),
            'up': re.search(r'<div class="title">(.*?)</div>', c).group(1).strip() if re.search(r'<div class="title">(.*?)</div>', c) else '',
            'hours': re.search(r'<div class="hours">(.*?)</div>', c).group(1).strip() if re.search(r'<div class="hours">(.*?)</div>', c) else '',
            'date': re.sub(r'\s+', ' ', date.group(1)).strip() if date else '', 'text': strip(body), 'url': link})
    form = re.search(r'<form method="GET" id="MoreContentForm\d+".*?</form>', s, re.S)
    if not form or not new: print('end at page', p, 'new', new); break
    q = re.findall(r'name="([^"]+)" value="([^"]*)"', form.group(0))
    from urllib.parse import urlencode
    url = 'https://steamcommunity.com/app/413150/homecontent/?' + urlencode(dict(q))
    if p % 10 == 0: print('page', p, 'reviews', len(out), flush=True)
    json.dump(out, open(f'{folder}/{flt}_{lang}.json', 'w'), ensure_ascii=False, indent=0)
    time.sleep(1.5)
json.dump(out, open(f'{folder}/{flt}_{lang}.json', 'w'), ensure_ascii=False, indent=0)
print('done', len(out))
