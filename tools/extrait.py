"""Extraction des blocs de texte du script, EN aligné sur JP -> out/blocs.tsv

    python tools/extrait.py "Dive Alert - Matt's Version (USA, Europe).ngc" "Dive Alert - Burn Hen (Japan).ngc"

Colonnes : cle (section:décalage EN, hex) | nb_refs | EN | JP
Ordre : section, puis ordre de la 1re instruction qui affiche le bloc (ordre du code).
"""
import os
import sys
import difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vm      # noqa: E402
import texte   # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cle_op(op, arg):
    return (op, b'' if op in vm.TEXTE + vm.SAUTS else bytes(arg))


def aligne(a, j):
    be, bj = vm.bornes(a), vm.bornes(j)
    res = []
    for sid in sorted(be, key=lambda s: be[s][0]):
        pe, fe = be[sid]
        pj, fj = bj[sid]
        ie, te = vm.analyse(a, pe, fe)
        ij, tj = vm.analyse(j, pj, fj, tolerant=True)
        ke = sorted(ie)
        kj = sorted(ij)
        se = [cle_op(*ie[k]) for k in ke]
        sj = [cle_op(*ij[k]) for k in kj]
        sm = difflib.SequenceMatcher(None, se, sj, autojunk=False)
        corr = {}
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                for d in range(i2 - i1):
                    corr[ke[i1 + d]] = kj[j1 + d]
        vus = {}
        for k in ke:
            op, arg = ie[k]
            if op not in vm.TEXTE:
                continue
            off = int.from_bytes(arg, 'little')
            jtxt = ''
            if k in corr and ij[corr[k]][0] in vm.TEXTE:
                offj = int.from_bytes(ij[corr[k]][1], 'little')
                jtxt = texte.decode(vm.bloc(j, pj, offj), True)
            if off in vus:
                r = vus[off]
                r[1] += 1
                if jtxt and jtxt not in r[3]:
                    r[3] += ' ## ' + jtxt
                continue
            r = ['%02x:%04x' % (sid, off), 1, texte.decode(vm.bloc(a, pe, off)), jtxt]
            vus[off] = r
            res.append(r)
    return res


if __name__ == '__main__':
    a = vm.rom(sys.argv[1])
    j = vm.rom(sys.argv[2])
    res = aligne(a, j)
    os.makedirs(os.path.join(RACINE, 'out'), exist_ok=True)
    with open(os.path.join(RACINE, 'out', 'blocs.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        for r in res:
            f.write('%s\t%d\t%s\t%s\n' % tuple(r))
    print(len(res), 'blocs ;', sum(1 for r in res if not r[3]), 'sans JP')
