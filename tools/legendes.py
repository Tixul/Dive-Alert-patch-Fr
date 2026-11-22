"""Légendes de la présentation (sprites) : sigle « SAS » (3 lignes, initiales colorées) et « Gardiens ».
Tuiles réécrites sur place ; les cases vides partagées (390, 237) ne doivent pas recevoir d'encre."""


def _grille(tuiles_lignes):
    g = []
    for r, ligne in enumerate(tuiles_lignes):
        for c, t in enumerate(ligne):
            g.append((t, 8 * c, 8 * r))
    return g


SAS = {'base': 0x12EE98, 't0': 382, 'vide': 390,
       'grille': _grille([list(range(382, 391)), list(range(391, 397)) + [390] * 3,
                          list(range(397, 404)) + [390] * 2, list(range(404, 411)) + [390] * 2]),
       'lignes': [0, 9, 18],
       'fr': ['Sous-marin', 'Armé', 'Spécial']}
GARD = {'base': 0x131988, 't0': 227, 'vide': 237,
        'grille': _grille([list(range(227, 237))]),
        'lignes': [0], 'fr': ['Les Gardiens']}


def _lit(a, L):
    xs = [x for t, x, y in L['grille']]
    ys = [y for t, x, y in L['grille']]
    w, h = max(xs) + 8, max(ys) + 8
    img = [[0] * w for _ in range(h)]
    for t, x, y in L['grille']:
        o = L['base'] + 16 * (t - L['t0'])
        for yy in range(8):
            v = a[o + 2 * yy] | a[o + 2 * yy + 1] << 8
            for xx in range(8):
                img[y + yy][x + xx] = (v >> (14 - 2 * xx)) & 3
    return img


def _segs(img, y0, h):
    w = len(img[0])
    cols = [any(img[y][x] for y in range(y0, min(y0 + h, len(img)))) for x in range(w)]
    out = []
    x = 0
    while x < w:
        if cols[x]:
            d = x
            while x < w and cols[x]:
                x += 1
            out.append((d, x))
        else:
            x += 1
    return out


# Lettres d'origine : (légende, haut de ligne, x0, x1) dans l'image reconstituée (_lit) ; relues dans
# VOTRE ROM, aucun texte du jeu n'est stocké ici.
POSITIONS = {
    'A': ('SAS', 9, 0, 7),
    'G': ('GARD', 0, 26, 33),
    'S': ('SAS', 0, 0, 7),
    'T': ('GARD', 0, 0, 7),
    'a': ('SAS', 0, 40, 45),
    'b': ('SAS', 18, 14, 19),
    'c': ('SAS', 0, 56, 62),
    'd': ('SAS', 9, 39, 45),
    'e': ('SAS', 0, 27, 32),
    'h': ('GARD', 0, 8, 13),
    'i': ('SAS', 0, 53, 55),
    'm': ('SAS', 0, 33, 39),
    'n': ('SAS', 18, 42, 47),
    'o': ('SAS', 9, 21, 27),
    'r': ('SAS', 9, 8, 13),
    's': ('SAS', 0, 15, 20),
    't': ('SAS', 0, 21, 26),
    'u': ('SAS', 18, 8, 13),
    'y': ('SAS', 0, 8, 14),
}


def glyphes(a):
    imgs = {'SAS': _lit(a, SAS), 'GARD': _lit(a, GARD)}
    out = {}
    for c, (nom, y0, d, f) in POSITIONS.items():
        img = imgs[nom]
        out[c] = [img[y][d:f] if y < len(img) else [0] * (f - d) for y in range(y0, y0 + 9)]
    return out


def _m(lignes, coul=1):
    return [[coul if ch == '#' else 0 for ch in l] for l in lignes]


AJOUTS = {
    'L': _m(['##.....', '##.....', '##.....', '##.....', '##.....', '##.....', '##.....', '#######', '.......']),
    'è': _m(['.#...', '..#..', '.....', '.###.', '##..#', '#####', '##...', '.####', '.....']),
    'é': _m(['...#.', '..#..', '.....', '.###.', '##..#', '#####', '##...', '.####', '.....']),
    'p': _m(['.....', '.....', '.....', '####.', '##..#', '##..#', '####.', '##...', '##...']),
    'l': _m(['##', '##', '##', '##', '##', '##', '##', '##', '..']),
    '-': _m(['....', '....', '....', '....', '....', '####', '....', '....', '....']),
}


def compose(g, L):
    w = max(x for t, x, y in L['grille']) + 8
    h = max(y for t, x, y in L['grille']) + 8
    img = [[0] * w for _ in range(h)]
    for y0, txt in zip(L['lignes'], L['fr']):
        x = 0
        for k, c in enumerate(txt):
            if c == ' ':
                x += 4
                continue
            gl = g[c]
            for yy in range(9):
                if y0 + yy < h:
                    for xx, v in enumerate(gl[yy]):
                        if v:
                            assert x + xx < w, (txt, x + xx)
                            img[y0 + yy][x + xx] = v
            x += len(gl[0]) + 1
    return img


def applique(rom, a):
    g = glyphes(a)
    for k, v in AJOUTS.items():
        g[k] = v
    for L in (SAS, GARD):
        img = compose(g, L)
        for t, x, y in L['grille']:
            b = bytearray()
            for yy in range(8):
                w = 0
                for xx in range(8):
                    w |= img[y + yy][x + xx] << (14 - 2 * xx)
                b += bytes([w & 0xFF, w >> 8])
            if t == L['vide']:
                assert not any(b), ('case vide partagée touchée', L['fr'], x, y)
                continue
            o = L['base'] + 16 * (t - L['t0'])
            rom[o:o + 16] = b
