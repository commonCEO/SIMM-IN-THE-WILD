# Reads public Steam discussion threads of one game, politely, for counting.
# usage: python3 -I steam_threads.py <folder> <thread id> ...
import subprocess, sys, re, html, json, time, os
folder = sys.argv[1]; ids = sys.argv[2:]
strip = lambda s: re.sub(r'[ \t]+', ' ', re.sub(r'\n\s*\n+', '\n', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', '\n', re.sub(r'<blockquote.*?</blockquote>', '', s, flags=re.S)))))).strip()
out = []
for i in ids:
    t = {'id': i, 'title': '', 'op': '', 'replies': []}
    for page in range(1, 6):
        f = f'{folder}/threads/{i}_{page}.html'
        r = subprocess.run(['curl', '-sS', '-m', '50', '--compressed', '-o', f, '-w', '%{http_code}', f'https://steamcommunity.com/app/413150/discussions/0/{i}/?ctp={page}'], capture_output=True, text=True)
        time.sleep(1.3)
        if r.stdout != '200': print(i, page, r.stdout); break
        s = open(f, encoding='utf8').read()
        if page == 1:
            m = re.search(r'<div class="topic">(.*?)</div>', s, re.S); t['title'] = strip(m.group(1)) if m else ''
            m = re.search(r'<div class="forum_op">.*?<div class="content">(.*?)</div>', s, re.S); t['op'] = strip(m.group(1)) if m else ''
        got = [strip(x) for x in re.findall(r'<div class="commentthread_comment_text"[^>]*>(.*?)</div>', s, re.S)]
        t['replies'] += got
        m = re.search(r'of <span id="[^"]*_pagetotal">([\d,]+)</span>', s)
        total = int(m.group(1).replace(',', '')) if m else len(t['replies'])
        if len(t['replies']) >= total or not got: break
    t['total'] = total if 'total' in dir() else len(t['replies'])
    out.append(t); print(i, '|', t['title'][:80], '| replies', len(t['replies']), 'of', t['total'], flush=True)
json.dump(out, open(folder + '/threads.json', 'w'), ensure_ascii=False, indent=0)
