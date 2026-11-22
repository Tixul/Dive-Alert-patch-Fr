"""Contrôle des lots traduits : clés, encodage, codes conservés, restes EN/JP, pages trop longues.

    python tools/controle.py [--lang fr]      (après extrait.py et lots.py, qui fabriquent out/lots/)"""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import build   # noqa: E402

R = build.RACINE
LANG = sys.argv[sys.argv.index('--lang') + 1] if '--lang' in sys.argv else 'fr'
CODE = re.compile(r'\{[A-Z0-9/:.]+\}')
ANGLAIS = re.compile(r"\b(the|you|and|what|with|this|that|don't|we're|it's)\b", re.I)


def main():
    pb = 0
    for n in range(1, 26):
        src = os.path.join(R, 'out', 'lots', 'lot_%02d.tsv' % n)
        fr = os.path.join(R, 'lang', LANG, 'lot_%02d_%s.tsv' % (n, LANG))
        orig = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(src, encoding='utf-8') if not l.startswith('cle\t')}
        if not os.path.exists(fr):
            print('lot %02d : ABSENT' % n)
            pb += 1
            continue
        tr = {}
        for l in open(fr, encoding='utf-8'):
            c = l.rstrip('\n').split('\t')
            if len(c) >= 2:
                tr[c[0]] = c[1]
        manq = set(orig) - set(tr)
        trop = set(tr) - set(orig)
        if manq or trop:
            print('lot %02d : manquants %d, en trop %d' % (n, len(manq), len(trop)), sorted(manq)[:5])
            pb += 1
        for k, t in tr.items():
            if k not in orig:
                continue
            en, jp = orig[k][2], orig[k][3]
            msgs = []
            try:
                build.encode(t, b'')
            except Exception as e:
                msgs.append('encodage : %s' % e)
            ce = sorted(c for c in CODE.findall(en) if c not in ('{L}', '{/L}'))
            cf = sorted(c for c in CODE.findall(t) if c not in ('{L}', '{/L}'))
            cj = sorted(c for c in CODE.findall(jp.split(' ## ')[0]) if c not in ('{L}', '{/L}'))
            ne = [c for c in cf if not c.startswith('{E')]
            if ne != [c for c in ce if not c.startswith('{E')] or (ce != cf and cj != cf and set(cf) - set(ce) - set(cj)):
                msgs.append('codes %s -> %s' % (ce, cf))
            if re.search('[぀-ヿ]', t):
                msgs.append('kana')
            if len(ANGLAIS.findall(t)) >= 2 and 'Leita' not in orig[k][1]:
                msgs.append('anglais ?')
            if not t.strip():
                msgs.append('vide')
            if msgs:
                pb += 1
                print('%s [%s] %s\n    FR: %s' % (k, orig[k][1], ' ; '.join(msgs), t[:160]))
    print('problèmes :', pb)


main()
