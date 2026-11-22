"""Découpe out/blocs.tsv (extrait.py) en lots de traduction -> out/lots/lot_NN.tsv

    python tools/lots.py

Colonnes : cle | perso | EN | JP. Blocs uniques, dans l'ordre du code ; un bloc dont le texte anglais
existe déjà n'apparaît qu'une fois (build.py donne aux doublons la traduction de la 1re occurrence).
200 blocs par lot : la même numérotation que lang/fr/lot_NN_fr.tsv."""
import os
import re
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERSOS = {0x00: 'Matt (héros)', 0x01: 'Becky (héroïne)', 0x02: 'Sally Suez (capitaine pirate)',
          0x03: 'mécanicien de Sally', 0x04: 'programmeur de Sally', 0x05: 'Mihara',
          0x06: 'CDH (Cur Deus Homo)', 0x07: 'voix système / opérateur',
          0x08: 'Bryce (Navicom, garçon)', 0x09: 'Chino (Navicom, garçon)', 0x0a: 'Aidan (Navicom, garçon)',
          0x0b: 'Chris (Navicom, garçon)', 0x0c: 'Will (Navicom, garçon)', 0x0d: 'Mo-chu (Navicom, mâle)',
          0x0e: 'Crissy (Navicom, fille)', 0x0f: 'Ezra (Navicom, fille)', 0x10: 'Hannah (Navicom, fille)',
          0x11: 'Sam (Navicom, fille)', 0x12: 'Leita (Navicom, fille)', 0x13: 'Myala (Navicom, fillette)'}
TAILLE = 200


def main():
    lignes = [l.rstrip('\n').split('\t') for l in open(os.path.join(RACINE, 'out', 'blocs.tsv'), encoding='utf-8')]
    vus = set()
    uniq = []
    perso_prec = {}
    for cle, n, en, jp in lignes:
        sec = cle[:2]
        m = re.match(r'\{P:(..)\.(..)\}', en)
        if m:
            p = int(m.group(1), 16)
            perso = PERSOS.get(p, 'perso %02x' % p)
            perso_prec[sec] = perso
        else:
            perso = '(suite) ' + perso_prec.get(sec, '?')
        if en in vus:
            continue
        vus.add(en)
        en2 = re.sub(r'^\{P:..\...\}', '', en).replace('|', ' ').replace('  ', ' ')
        jp2 = re.sub(r'\{P:..\...\}', '', jp).replace('|', ' ')
        uniq.append((cle, perso, en2, jp2))
    d = os.path.join(RACINE, 'out', 'lots')
    os.makedirs(d, exist_ok=True)
    nb = 0
    for i in range(0, len(uniq), TAILLE):
        nb += 1
        with open(os.path.join(d, 'lot_%02d.tsv' % nb), 'w', encoding='utf-8', newline='\n') as f:
            f.write('cle\tperso\tEN\tJP\n')
            for r in uniq[i:i + TAILLE]:
                f.write('\t'.join(r) + '\n')
    print(len(uniq), 'blocs uniques ;', nb, 'lots dans out/lots/')


main()
