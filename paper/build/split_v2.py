#!/usr/bin/env python3
"""Split the release-2 HTML (history/v2/paper.html) into section files v2parts/*.html and style.css.
These are the inputs of apply_pl.py, which applies the documented release-3 corrections."""
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent; PROD = HERE.parents[1]
s = (PROD / 'history/v2/paper.html').read_text()
out = HERE / 'v2parts'; out.mkdir(exist_ok=True)
(out / 'style.css').write_text(s[s.find('<style>') + 7:s.find('</style>')])
body = s[s.find('<body'):]; body = body[body.find('>') + 1:body.rfind('</body>')]
idx = [m.start() for m in re.finditer(r'<section', body)]
(out / '00_title.html').write_text(body[:idx[0]])
for n, (a, b) in zip(['01', '02', '03', '04', '05', '06', '07', 'refs', 'a1'], zip(idx, idx[1:] + [len(body)])):
    (out / f'{n}.html').write_text(body[a:b])
print('ok')
