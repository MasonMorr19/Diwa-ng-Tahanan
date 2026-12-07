"""Learn a token-feature tagger from the existing tags.tsv and apply it to new pairs.
Usage: python3 tools/tatoeba_tagger.py TAGS_TSV NEW_TGL NEW_ENG [WORDS_DIR] | --eval
Rules are learned from the rows already tagged (a feature must predict a tag in 90%+ of
6+ rows). Held-out check on 900 rows: grammar precision 0.96, recall 0.87; word links 0.99/0.97."""
import csv, re, sys, collections, random
def feats(s):
    toks = re.findall(r"[a-zñ'\-]+", s.lower())
    f = set()
    for t in toks:
        f.add('w:'+t)
        for n in (2,3,4):
            if len(t) > n+1: f.add('p:'+t[:n]); f.add('s:'+t[-n:])
        m = re.match(r"^[^aeiou]?(um|in)[aeiou]", t)
        if m and len(t) > 4: f.add('i:'+m.group(1))
        if re.match(r"^([a-z]{1,2})\1", t): f.add('redup')
    for a, b in zip(toks, toks[1:]): f.add('b:'+a+' '+b)
    return f
def learn(rows, minc=6, prec=0.9):
    fc = collections.Counter(); ft = collections.defaultdict(collections.Counter)
    for r in rows:
        tags = [t for t in r['grammar'].split(',') if t]
        for x in feats(r['tagalog']):
            fc[x] += 1
            for t in tags: ft[x][t] += 1
    rules = collections.defaultdict(set)
    for x, n in fc.items():
        if n < minc: continue
        for t, k in ft[x].items():
            if k / n >= prec: rules[t].add(x)
    return rules
def wordmap(rows, minc=2, prec=0.9):
    fc = collections.Counter(); fw = collections.defaultdict(collections.Counter)
    for r in rows:
        ws = [w for w in r['words'].split(',') if w]
        for x in set(re.findall(r"[a-zñ'\-]+", r['tagalog'].lower())):
            fc[x] += 1
            for w in ws: fw[x][w] += 1
    m = collections.defaultdict(set)
    for x, n in fc.items():
        if n < minc: continue
        for w, k in fw[x].items():
            if k / n >= prec: m[x].add(w)
    return m
def tag(s, rules, order):
    f = feats(s); return [t for t in order if rules[t] & f]
def link(s, wm):
    out = []
    for x in re.findall(r"[a-zñ'\-]+", s.lower()):
        for w in sorted(wm.get(x, ())):
            if w not in out: out.append(w)
    return out
if __name__ == '__main__':
    rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    order = [t for t, _ in collections.Counter(t for r in rows for t in r['grammar'].split(',') if t).most_common()]
    if '--eval' in sys.argv:
        random.seed(7); random.shuffle(rows); test, train = rows[:900], rows[900:]
        rules = learn(train); wm = wordmap(train)
        tp = fp = fn = 0; wtp = wfp = wfn = 0
        for r in test:
            g = set(t for t in r['grammar'].split(',') if t); p = set(tag(r['tagalog'], rules, order))
            tp += len(g & p); fp += len(p - g); fn += len(g - p)
            gw = set(w for w in r['words'].split(',') if w); pw = set(link(r['tagalog'], wm))
            wtp += len(gw & pw); wfp += len(pw - gw); wfn += len(gw - pw)
        print('grammar precision %.2f recall %.2f' % (tp/(tp+fp), tp/(tp+fn)))
        print('words precision %.2f recall %.2f' % (wtp/(wtp+wfp), wtp/(wtp+wfn)))
        sys.exit()
    rules = learn(rows); wm = wordmap(rows)
    import os
    names = {n[:-3].lower(): n[:-3] for n in os.listdir(sys.argv[4]) if n.endswith('.md')} if len(sys.argv) > 4 else {}
    have = set(r['tagalog'].strip() for r in rows)
    tgl = open(sys.argv[2], encoding='utf-8').read().splitlines()
    eng = open(sys.argv[3], encoding='utf-8').read().splitlines()
    assert len(tgl) == len(eng)
    seen = set()
    for i, (t, e) in enumerate(zip(tgl, eng), 1):
        t, e = t.strip(), e.strip()
        if not t or t in have or t in seen: continue
        seen.add(t)
        ws = link(t, wm)
        for x in re.findall(r"[a-zñ'\-]+", t.lower()):
            if x in names and names[x] not in ws: ws.append(names[x])
        assert '\t' not in t + e
        print('\t'.join(['laser-%d' % i, '', t, e, ','.join(tag(t, rules, order)), ','.join(ws)]))
