"""Ghép bản dịch tiếng Việt (i18n_vi/src/*.txt, dạng 'số|bản dịch') với danh sách chuỗi gốc
(i18n_vi/src/msgids.json) thành i18n_vi/vi_terms.json, rồi điền vào từng tệp i18n_vi/<module>.po."""
import glob, json, re, sys, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
ids = json.load(open('i18n_vi/src/msgids.json', encoding='utf-8'))
tr = {}
for f in sorted(glob.glob('i18n_vi/src/vi_part*.txt')):
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip():
            continue
        i, t = line.split('|', 1)
        tr[ids[int(i)]] = t
missing = [i for i, x in enumerate(ids) if x not in tr]
# Kiểm tra giữ nguyên biến thay thế và thẻ QWeb
bad = []
for k, v in tr.items():
    for pat in (r'%\(\w+\)s', r'%s', r'\{\{[^}]+\}\}', r't-out=\\"[^\\]+\\"', r't-att-href=\\"[^\\]+\\"'):
        if sorted(re.findall(pat, k)) != sorted(re.findall(pat, v)):
            bad.append((k[:60], pat))
json.dump(tr, open('i18n_vi/vi_terms.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def fill(path):
    s = open(path, encoding='utf-8').read()
    blocks = s.split('\n\n')
    out = []
    for b in blocks:
        m = re.search(r'^msgid ((?:".*"\n?)+)msgstr ((?:".*"\n?)+)', b, re.M)
        if m:
            mid = ''.join(re.findall(r'"(.*)"', m.group(1)))
            if mid and mid in tr:
                b = b[:m.start(2)] + '"' + tr[mid] + '"' + ('\n' if m.group(2).endswith('\n') else '') + b[m.end(2):]
        out.append(b)
    s = '\n\n'.join(out)
    s = s.replace('"Language: \\n"', '"Language: vi_VN\\n"')
    open(path, 'w', encoding='utf-8').write(s)
for p in glob.glob('i18n_vi/*.po'):
    fill(p)
print(f'{len(tr)}/{len(ids)} chuỗi đã dịch; thiếu: {missing[:20]}; sai biến: {bad[:5]}')
sys.exit(1 if missing or bad else 0)
