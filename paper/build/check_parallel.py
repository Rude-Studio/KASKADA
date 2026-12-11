#!/usr/bin/env python3
"""Compare the PL and EN section sources of edition 3.2 (src32/, made by apply_v32.py).

For every section file it checks, and reports every failure (exit status = number of failures):
  1. TAGS     identical tag sequence (tag name + id/class/href/style/data-keys attributes);
  2. PH       identical multiset of {{placeholders}};
  3. MATH     identical sequence of numbers inside each <span class="m"> math element;
  4. CELLS    identical multiset of numbers in table cells (<td>, <th>, <caption>);
  5. PRE      identical numbers in <pre> blocks (algorithm listings, commands);
  6. REFS     identical bracketed citation numbers [n] (in document order).
Numbers are compared as sequences of digit runs, so decimal commas/points and digit-group separators
(spaces in Polish, commas in English) split them identically in both languages.
These checks catch dropped or altered numbers, tags, citations and placeholders. They do not check
that a translation means the same thing; that needs a human or independent reading (see qa/).
Usage: python3 -B check_parallel.py [srcdir]       (default: src32)
"""
import re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
BASE = HERE / (sys.argv[1] if len(sys.argv) > 1 else 'src32')
TAG = re.compile(r'<(/?)([a-zA-Z0-9]+)([^>]*)>')

def sig(s):
    out = []
    for m in TAG.finditer(s):
        attrs = dict(re.findall(r'(id|class|data-keys|href|style)="([^"]*)"', m.group(3)))
        if attrs.get('href') in {
            '../../review/RESPONSE.en.md', '../../review/RESPONSE.pl.md',
            '../../review/RESPONSE_ASTRA.en.md', '../../review/RESPONSE_ASTRA.pl.md',
        }:
            attrs['href'] = re.sub(r'\.(en|pl)\.md$', '.{lang}.md', attrs['href'])
        out.append((m.group(1), m.group(2).lower(), tuple(sorted(attrs.items()))))
    return out

def nums(text, lang):
    """Sequence of digit runs. Separators (decimal comma or point, digit-group spaces or commas)
    split runs identically in both languages: 0,250 / 0.250 and 203 280 221 / 203,280,221 agree."""
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'&[a-z]+;', ' ', text)
    text = re.sub(r'\{\{\w+\}\}', ' ', text)
    return re.findall(r'\d+', text)

def math_spans(s):
    """Text of every top-level <span class="m"> element (nested spans included)."""
    out, i = [], 0
    while True:
        i = s.find('<span class="m">', i)
        if i < 0: return out
        depth = 0
        for m in re.compile(r'<(/?)span\b[^>]*>').finditer(s, i):
            depth += -1 if m.group(1) else 1
            if depth == 0: j = m.end(); break
        else:
            raise ValueError(f'unclosed <span class="m"> at offset {i}')
        out.append(s[i:j]); i = j

def elements(s, tag):
    return re.findall(rf'<{tag}\b[^>]*>(.*?)</{tag}>', s, re.S)

def main():
    bad = 0
    pl_files = sorted((BASE / 'pl').glob('*.html'))
    assert pl_files, f'no sources in {BASE}'
    en_names = {p.name for p in (BASE / 'en').glob('*.html')}
    for name in sorted(en_names - {p.name for p in pl_files}):
        print('MISSING in pl:', name); bad += 1
    for p in pl_files:
        e = BASE / 'en' / p.name
        if not e.exists():
            print('MISSING in en:', p.name); bad += 1; continue
        a, b = p.read_text(), e.read_text()
        fails = []
        sa, sb = sig(a), sig(b)
        if sa != sb:
            i = next((k for k, (x, y) in enumerate(zip(sa, sb)) if x != y), min(len(sa), len(sb)))
            fails.append(f'TAGS {len(sa)}/{len(sb)} first diff at {i}: {sa[i:i+2]} vs {sb[i:i+2]}')
        pa, pb = Counter(re.findall(r'\{\{\w+\}\}', a)), Counter(re.findall(r'\{\{\w+\}\}', b))
        if pa != pb: fails.append(f'PH {set(pa) ^ set(pb)}')
        ma, mb = [nums(x, 'pl') for x in math_spans(a)], [nums(x, 'en') for x in math_spans(b)]
        if ma != mb:
            k = next((k for k, (x, y) in enumerate(zip(ma, mb)) if x != y), min(len(ma), len(mb)))
            fails.append(f'MATH {len(ma)}/{len(mb)} spans, first diff at #{k}: {ma[k:k+1]} vs {mb[k:k+1]}')
        for tag in ('td', 'th', 'caption'):
            ca = Counter(n for x in elements(a, tag) for n in nums(x, 'pl'))
            cb = Counter(n for x in elements(b, tag) for n in nums(x, 'en'))
            if ca != cb: fails.append(f'CELLS <{tag}> only-pl {dict(ca - cb)} only-en {dict(cb - ca)}')
        pre_a, pre_b = [nums(x, 'pl') for x in elements(a, 'pre')], [nums(x, 'en') for x in elements(b, 'pre')]
        if pre_a != pre_b: fails.append('PRE numbers differ')
        ra, rb = re.findall(r'\[(\d+(?:[,–-] ?\d+)*)\]', a), re.findall(r'\[(\d+(?:[,–-] ?\d+)*)\]', b)
        if ra != rb:
            k = next((k for k, (x, y) in enumerate(zip(ra, rb)) if x != y), min(len(ra), len(rb)))
            fails.append(f'REFS {len(ra)}/{len(rb)} citations, first diff at #{k}: {ra[k:k+1]} vs {rb[k:k+1]}')
        for f in fails: print(p.name, f)
        bad += len(fails)
        print('ok' if not fails else '--', p.name, f'tags={len(sa)} math={len(ma)} refs={len(ra)}')
    print('failures:', bad)
    return bad

if __name__ == '__main__':
    sys.exit(main())
