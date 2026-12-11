#!/usr/bin/env python3
"""Build the edition-3.2 paper (PL and EN): assemble the section sources of src32/ (made by apply_v32.py),
fill {{key}} facts from the evidence JSON and write product/paper/<lang>/paper.html.
PDF printing is a separate step: python3 -B print_pdf.py (standalone, Firefox + geckodriver).
Usage: python3 -B build.py [--no-pdf] [pl en]   (--no-pdf is accepted for compatibility; build.py never prints)"""
import json, re, sys
from statistics import median
from pathlib import Path
HERE = Path(__file__).resolve().parent
PROD = HERE.parents[1]                    # package root (contains paper/, research/, history/)

ORDER = ['00_title', '01', '02', '03', '04', '05', '05b', '06', '06b', '07', '08', 'refs', 'a1', 'b1', 'c1']
SRCDIR = HERE / 'src32'
LANG = {
    'pl': 'KASKADA: weryfikacja obliczeniowa 64-bitowego testu pierwszości i krytyczna replikacja pomiarów wydajności',
    'en': 'KASKADA: Computational Verification of a 64-bit Primality Test and Critical Replication of Performance Benchmarks',
}

def fmt_int(n, lang):
    s = f"{int(n):,}"
    return s.replace(',', ' ' if lang == 'en' else ' ')

def facts(lang):
    f = {
        'paper_title': LANG[lang],
        'other_paper': '../en/paper.html' if lang == 'pl' else '../pl/paper.html',
    }
    # The source records ratios matched by series. (FLINT/F) / (FLINT/D) = D/F.
    intel = json.loads((PROD / 'research/replication-intel/reanalysis_v31.json').read_text())
    prime64 = intel['datasets']['prime64']
    df = median(f_ratio / d_ratio for f_ratio, d_ratio in zip(
        prime64['F']['wall_ns']['ratios'], prime64['D']['wall_ns']['ratios'], strict=True
    ))
    f['b31_intel_DF_p64'] = f'{df:.2f}'.replace('.', ',' if lang == 'pl' else '.')
    v = json.loads((PROD / 'research/verification/results.json').read_text())
    for k in ['rows', 'below_2_32', 'exception_table_entries', 'high_lucas_inputs', 'high_lucas_fallback',
              'accepted_f', 'accepted_d', 'reference_errors', 'arithmetic_trials']:
        assert k in v, k
    assert v['rows'] == 31894014 and v['below_2_32'] == 2314 and v['exception_table_entries'] == 1937
    f['fg_rows'] = fmt_int(v['rows'], lang); f['fg_below_2_32'] = fmt_int(v['below_2_32'], lang)
    f['fg_exc'] = fmt_int(v['exception_table_entries'], lang); f['fg_high_lucas'] = fmt_int(v['high_lucas_inputs'], lang)
    f['fg_fallback'] = str(v['high_lucas_fallback']); f['fg_accepted_f'] = str(v['accepted_f'])
    f['fg_accepted_d'] = str(v['accepted_d']); f['fg_reference_errors'] = str(v['reference_errors'])
    f['fg_arith_trials'] = fmt_int(v['arithmetic_trials'], lang); f['fg_last'] = fmt_int(int(v['last']), lang)
    zipsize = v.get('zip_bytes', 203889146)
    lc = json.loads((PROD / 'research/verification/lucas_comparison.json').read_text())
    assert lc['mpu_version'] == '0.75' and lc['reference']['0'] + lc['reference']['1'] == lc['n']
    f['lucas_inputs'] = fmt_int(lc['n'], lang); f['lucas_accepts'] = fmt_int(lc['reference']['1'], lang)
    f['lucas_diffs'] = str(len(lc['mismatches']))
    f['fg_zip_bytes'] = fmt_int(zipsize, lang)
    log = (PROD / 'research/review-tools/logs/verify_errata.txt').read_text()
    m = re.search(r'failed checks: (\d+)', log); assert m and m.group(1) == '0', 'verify_errata must pass'
    f['errata_checks'] = str(sum(1 for l in log.splitlines() if re.match(r'E\d+\s+PASS', l)))
    f['ai_models'] = {'pl': 'w wydaniach 3 i 3.1 Runa (Claude) działała na modelu Claude Opus 5.5 firmy Anthropic (Claude Code), a Runa (Codex) jako agent OpenAI Codex z modelem <span class="nowrap">gpt-6.2-sol</span>; modele użyte w wydaniach 1–2 nie są zapisane w pakiecie',
                      'en': 'in releases 3 and 3.1 Runa (Claude) ran on Anthropic\'s Claude Opus 5.5 model (Claude Code) and Runa (Codex) as an OpenAI Codex agent with the <span class="nowrap">gpt-6.2-sol</span> model; the models used for releases 1–2 are not recorded in the package'}[lang]
    gen = SRCDIR / lang / 'facts.json'          # facts produced by the generated sections (mk06)
    if gen.exists(): f.update(json.loads(gen.read_text()))
    return f

def assemble(lang):
    f = facts(lang); parts = []
    for name in ORDER:
        p = SRCDIR / lang / f'{name}.html'
        if not p.exists(): raise SystemExit(f'missing section source {p}')
        parts.append(p.read_text())
    body = '\n'.join(parts)
    body = re.sub(r'\{\{([A-Za-z0-9_]+)\}\}', lambda m: f[m.group(1)] if m.group(1) in f else (_ for _ in ()).throw(KeyError(m.group(1))), body)
    css = (HERE / 'v2parts/style.css').read_text() + (HERE / 'v3.css').read_text()
    html = (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{LANG[lang]}</title>'
            f'<meta name="citation_title" content="{LANG[lang]}">\n'
            '<meta name="author" content="Konrad Wybraniec">\n'
            '<meta name="citation_author" content="Konrad Wybraniec">\n'
            f'<meta name="citation_language" content="{lang}">\n'
            '<meta name="citation_technical_report_institution" content="Rude Studio">\n'
            '<meta name="citation_technical_report_number" content="Research Paper 001">\n'
            '<meta name="citation_author_email" content="konrad.wybraniec@gmail.com">\n'
            '<meta name="DC.rights" content="Copyright (c) 2026 Konrad Wybraniec; CC BY 4.0 to the extent rights can be granted">\n'
            '<link rel="license" href="https://creativecommons.org/licenses/by/4.0/">\n'
            '<link rel="related" href="https://github.com/Rude-Studio/KASKADA" title="KASKADA repository">\n'
            '<meta name="version" content="3.2">\n'
            '<meta name="DC.contributor" content="Runa (Claude) — AI Research Contributor">\n'
            '<meta name="DC.contributor" content="Runa (Codex) — AI Research Contributor">\n'
            '<meta name="DC.contributor" content="Fable — AI Research Reviewer">\n'
            '<meta name="DC.contributor" content="Astra — AI Research Reviewer">\n'
            f'<style>{css}</style></head>\n<body>{body}\n</body></html>\n')
    assert '{{' not in html, 'unfilled placeholder'
    out = PROD / 'paper' / lang; out.mkdir(parents=True, exist_ok=True)
    (out / 'paper.html').write_text(html)
    return out / 'paper.html'

if __name__ == '__main__':
    langs = [a for a in sys.argv[1:] if a in LANG] or ['pl', 'en']
    for lang in langs:
        p = assemble(lang); print('html', p, p.stat().st_size)
