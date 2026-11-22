"""Chaînes d'interface hors script (0x378CE-0x41C96 : menus, boutique, équipement, messages de mission).

    python tools/hors.py ROM_US        -> out/hors_en.tsv (adresse, capacité, références, texte anglais)

lang/<code>/hors*.tsv : `adr <TAB> texte` (adr = début de la chaîne anglaise, hex). Texte brut à écrire,
préfixe `$`/`#` compris (mode d'affichage hérité du japonais, à garder comme l'anglais).
  '|' = fin de ligne d'une boîte à 12 colonnes (la ligne est complétée d'espaces jusqu'à 12) ;
  '·' = espace explicite (pour les mises en page alignées) ; accents : police.CODES.
Capacité = octets jusqu'au prochain octet non nul (réserve de chaînes C, alignement compris), moins
le zéro final. Plus long : relogé sur la puce 2 si la chaîne est désignée par un pointeur 32 bits
(tableaux d'aide), sinon erreur.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import police   # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def enveloppe(txt):
    """'~$texte libre' -> lignes de 12 colonnes séparées par '|' (mots entiers)."""
    pre = ''
    while txt and txt[0] in '$#':
        pre += txt[0]
        txt = txt[1:]
    lignes = []
    cur = ''
    for m in txt.split(' '):
        if m in ('?', '!', ':', ';') and cur and len(cur) + 2 > 12:
            m = cur.split(' ')[-1] + m          # ponctuation : pas seule en début de ligne
            cur = ' '.join(cur.split(' ')[:-1])
        if not cur:
            cur = m
        elif len(cur) + 1 + len(m.replace('…', '...')) <= 12 and len(cur.replace('…', '...')) + 1 + len(m.replace('…', '...')) <= 12:
            cur += ' ' + m
        else:
            lignes.append(cur)
            cur = m
    lignes.append(cur)
    return pre + '|'.join(lignes)


def code(txt):
    if txt.startswith('~'):
        txt = enveloppe(txt[1:])
    lignes = txt.replace('…', '...').split('|')
    s = ''
    for k, l in enumerate(lignes):
        if k < len(lignes) - 1:
            pre = len(l) - len(l.lstrip('$#')) if k == 0 else 0
            l = l + ' ' * (12 + pre - len(l)) if len(l) - pre < 12 else l
            assert len(l) - pre == 12, 'ligne > 12 : %r' % l
        s += l
    s = s.replace('·', ' ').replace('¶', chr(10))
    if any(c in police.CODES for c in s):
        # mode `$` (hiragana) : codes 0xA6-0xDD convertis -> accents faux ; `#` les laisse
        s = s.replace('$', '#')
    out = bytearray()
    for c in s:
        if c in police.CODES:
            out.append(police.CODES[c])
        elif c == '…':
            out += b'...'
        elif 0x20 <= ord(c) < 0x7F or c == chr(10):
            out.append(ord(c))
        else:
            raise ValueError('caractère %r dans %r' % (c, txt))
    return bytes(out)


def capacite(a, adr):
    k = adr
    while a[k] != 0:
        k += 1
    while a[k] == 0:
        k += 1
    return k - adr - 1


def pointeurs(a, adr):
    """Pointeurs 32 bits (données) + adresses 24 bits d'un `lda r,(adr)` (F1/F2 adr 3x) dans le code.
    Renvoie des (position, taille)."""
    v = (adr + 0x200000).to_bytes(4, 'little')
    r = []
    i = a.find(v)
    while i >= 0:
        r.append((i, 4))
        i = a.find(v, i + 1)
    v3 = v[:3]
    i = a.find(v3, 0, 0x36000)
    while i >= 0:
        if a[i - 1] in (0xF1, 0xF2) and (a[i + 3] & 0xF0) == 0x30 and (i, 4) not in r:
            r.append((i, 3))
        i = a.find(v3, i + 1, 0x36000)
    # pointeur poussé en deux mots : pushw haut ; pushw bas  (0B hh hh 0B ll ll)
    v = adr + 0x200000
    pw = bytes([0x0B, (v >> 16) & 0xFF, (v >> 24) & 0xFF, 0x0B, v & 0xFF, (v >> 8) & 0xFF])
    i = a.find(pw, 0, 0x36000)
    while i >= 0:
        r.append((i, 'pw'))
        i = a.find(pw, i + 1, 0x36000)
    return r


DOSSIER = os.path.join(RACINE, 'lang', 'fr')      # fixé par build.py (--lang)


def lit():
    import glob
    tr = []
    for f in sorted(glob.glob(os.path.join(DOSSIER, 'hors*.tsv'))):
        tr += _lit(f)
    return tr


def extrait(a):
    """Chaînes d'interface de la ROM : [(adr, capacité, nb de références, texte)] ; '·' = espace, '¶' = ligne."""
    import re
    out = []
    for m in re.finditer(rb'[\x20-\x7e\x0a]{2,}\x00', a[0x378C0:0x41CA0]):
        s = m.group()[:-1]
        adr = 0x378C0 + m.start()
        if not re.search(rb'[A-Za-z]{2}', s):
            continue
        out.append((adr, capacite(a, adr), len(pointeurs(a, adr)),
                    s.decode('latin-1').replace(' ', '·').replace('\n', '¶')))
    return out


def _lit(f):
    tr = []
    for ligne in open(f, encoding='utf-8'):
        ligne = ligne.rstrip('\n')
        if not ligne or ligne.startswith('#!'):
            continue
        c = ligne.split('\t')
        tr.append((int(c[0], 16), c[1]))
    return tr


def applique(rom, base, puce2):
    """rom : bytearray (4 Mio) ; base : ROM anglaise d'origine ; puce2 : premier octet libre (fichier).
    Renvoie (nouvelle fin puce2, rapport)."""
    rap = []
    for adr, txt in lit():
        b = code(txt)
        cap = capacite(base, adr)
        if len(b) <= cap:
            rom[adr:adr + cap + 1] = b + b'\0' * (cap + 1 - len(b))
            continue
        ps = pointeurs(base, adr)
        if not ps:
            raise ValueError('%06x trop long (%d > %d) sans pointeur : %r' % (adr, len(b), cap, txt))
        rom[puce2:puce2 + len(b) + 1] = b + b'\0'
        for p, n in ps:
            nv = puce2 + 0x600000
            if n == 'pw':
                rom[p + 1:p + 3] = (nv >> 16).to_bytes(2, 'little')
                rom[p + 4:p + 6] = (nv & 0xFFFF).to_bytes(2, 'little')
            else:
                rom[p:p + n] = nv.to_bytes(4, 'little')[:n]
        rap.append('%06x relogé en %06x (%d pointeur(s))' % (adr, puce2, len(ps)))
        puce2 = (puce2 + len(b) + 2) & ~1
    return puce2, rap


if __name__ == '__main__':
    a = open(sys.argv[1], 'rb').read()
    os.makedirs(os.path.join(RACINE, 'out'), exist_ok=True)
    with open(os.path.join(RACINE, 'out', 'hors_en.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('adr\tcapacite\treferences\ttexte\n')
        for r in extrait(a):
            f.write('%06x\t%d\t%d\t%s\n' % r)
    print('out/hors_en.tsv')
