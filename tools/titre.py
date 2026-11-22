"""Écran titre : NEW GAME / CONTINUE -> COMMENCER / CONTINUER.

Chargeur 0x2118AE : pushw 0xD0 (13 tuiles) ; ld XWA,0x2910BC ; pushw 0x19A -> tuiles 0x19A..
Carte : 0x290FFC (largeur 32 mots), copiée en zone x=7, y=14, l=7, h=3 (ou 2 sans sauvegarde) par
0x21193D / 0x211964 / 0x21198F (+ pointeur de données 0x91394). Ligne 0 = NEW GAME (attr 0x26),
ligne 1 = ombre (tuile 7), ligne 2 = CONTINUE (attr 0x2E). Indices relatifs à 0x19A.
Nouveau : 20 tuiles (13/14 = copie de ce que la RAM vidéo contient en 0x1A7/0x1A8), largeur 8.
"""
TUILES = 0x910BC
CARTE = 0x90FFC
LARG = 9
GLYPHE_R = ['11111.', '22..22', '22..22', '22222.', '33.33.', '33..33']   # lignes 2-7


def tuile(a, k):
    g = a[TUILES + 16 * k:TUILES + 16 * k + 16]
    return [[(g[2 * y] | g[2 * y + 1] << 8) >> (14 - 2 * x) & 3 for x in range(8)] for y in range(8)]


def bande(a, idx):
    """Liste d'indices -> image 8 x (8*n) (liste de lignes)."""
    ts = [tuile(a, k) for k in idx]
    return [sum((t[y] for t in ts), []) for y in range(8)]


def lettres(img):
    """Découpe une bande en glyphes (colonnes non vides contiguës)."""
    w = len(img[0])
    cols = [any(img[y][x] for y in range(8)) for x in range(w)]
    out = []
    x = 0
    while x < w:
        if cols[x]:
            d = x
            while x < w and cols[x]:
                x += 1
            out.append([row[d:x] for row in img])
        else:
            x += 1
    return out


def glyphes(a):
    ng = lettres(bande(a, range(7)))           # N E W G A M E
    co = lettres(bande(a, [8, 9, 10, 11, 0, 12, 6]))   # C O N T I N U E
    g = {'N': ng[0], 'E': ng[1], 'W': ng[2], 'G': ng[3], 'A': ng[4], 'M': ng[5],
         'C': co[0], 'O': co[1], 'T': co[3], 'I': co[4], 'U': co[6]}
    r = [[0] * 6 for _ in range(8)]
    for y, l in enumerate(GLYPHE_R):
        for x, c in enumerate(l):
            r[y + 2][x] = 0 if c == '.' else int(c)
    g['R'] = r
    return g, ng, co


def compose(g, mot, largeur=8 * LARG):
    img = [[] for _ in range(8)]
    for k, c in enumerate(mot):
        for y in range(8):
            img[y] += g[c][y] + ([0] if k < len(mot) - 1 else [])
    w = len(img[0])
    assert w <= largeur, (mot, w)
    pad = 1
    return [[0] * pad + row + [0] * (largeur - w - pad) for row in img], w


def code_tuile(t):
    b = bytearray()
    for y in range(8):
        w = 0
        for x in range(8):
            w |= t[y][x] << (14 - 2 * x)
        b += bytes([w & 0xFF, w >> 8])
    return bytes(b)


VRAM_1A7 = bytes.fromhex('000f000000000000000f000000000000' * 2)


def applique(rom, base, ici, vram_1a7_1a8=VRAM_1A7):
    """rom : bytearray ; base : ROM anglaise ; ici : emplacement fichier libre (puce 2).
    Renvoie la fin utilisée."""
    g, _, _ = glyphes(base)
    m1, _ = compose(g, 'COMMENCER')
    m2, _ = compose(g, 'CONTINUER')
    libres = [0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 15, 16, 17, 18, 19]
    tuiles = {}            # octets -> index
    data = [base[TUILES + 16 * k:TUILES + 16 * k + 16] for k in range(13)]
    data += [vram_1a7_1a8[:16], vram_1a7_1a8[16:32]] + [bytes(16)] * 5

    def idx(img, x0):
        t = [row[x0:x0 + 8] for row in img]
        b = code_tuile(t)
        if b not in tuiles:
            k = libres.pop(0)
            tuiles[b] = k
            data[k] = b
        return tuiles[b]
    l1 = [idx(m1, 8 * c) for c in range(LARG)]
    l2 = [idx(m2, 8 * c) for c in range(LARG)]
    # carte : 3 lignes de 32 mots
    carte = bytearray(32 * 2 * 3)
    for c in range(LARG):
        carte[2 * c:2 * c + 2] = (0x2600 | l1[c]).to_bytes(2, 'little')
        carte[64 + 2 * c:64 + 2 * c + 2] = (0x2600 | 7).to_bytes(2, 'little')
        carte[128 + 2 * c:128 + 2 * c + 2] = (0x2E00 | l2[c]).to_bytes(2, 'little')
    bloc_t = b''.join(data)
    rom[ici:ici + len(bloc_t)] = bloc_t
    t_cpu = ici + 0x600000
    ici2 = ici + len(bloc_t)
    rom[ici2:ici2 + len(carte)] = carte
    c_cpu = ici2 + 0x600000
    # chargeur des tuiles
    assert base[0x118AE:0x118B6] == bytes.fromhex('0bd00040bc102900')
    rom[0x118AF:0x118B1] = (len(bloc_t)).to_bytes(2, 'little')
    rom[0x118B2:0x118B6] = t_cpu.to_bytes(4, 'little')
    # carte : 3 appels + pointeur de données ; largeur 7 -> 8
    for p in (0x1193E, 0x11965, 0x11990):
        assert base[p:p + 4] == (0x290FFC).to_bytes(4, 'little')
        rom[p:p + 4] = c_cpu.to_bytes(4, 'little')
        assert base[p + 8:p + 11] == bytes([0x0B, 0x07, 0x00]), hex(p)
        rom[p + 9] = LARG
    assert base[0x91394:0x91398] == (0x290FFC).to_bytes(4, 'little')
    rom[0x91394:0x91398] = c_cpu.to_bytes(4, 'little')
    return ici2 + len(carte)


# ---- sous-titre « MATT'S VERSION » / « BECKY'S VERSION » (plan 0, lignes 4-5 de la carte 20x6) ----
SOUS = {'matt': (0x904E0, 0x901E0, 'VERSION MATT'), 'becky': (0xAC894, 0xAC594, 'VERSION BECKY')}


def _tuile_brute(a, bloc, rel, attr):
    g = a[bloc + 16 * rel:bloc + 16 * rel + 16]
    t = [[(g[2 * y] | g[2 * y + 1] << 8) >> (14 - 2 * x) & 3 for x in range(8)] for y in range(8)]
    if attr & 0x80:
        t = [row[::-1] for row in t]
    if attr & 0x40:
        t = t[::-1]
    return t


def sous_titre(a, version):
    bloc, carte, _ = SOUS[version]
    img = [[0] * 160 for _ in range(16)]
    rels = set()
    for r in (4, 5):
        for c in range(20):
            w = int.from_bytes(a[carte + (r * 32 + c) * 2:carte + (r * 32 + c) * 2 + 2], 'little')
            if w == 0:
                continue
            rel = w & 0x1FF
            rels.add(rel)
            t = _tuile_brute(a, bloc, rel, w >> 8)
            for y in range(8):
                img[(r - 4) * 8 + y][c * 8:c * 8 + 8] = t[y]
    return img, sorted(rels)


def lettres16(img):
    w = len(img[0])
    cols = [any(img[y][x] for y in range(16)) for x in range(w)]
    out = []
    x = 0
    while x < w:
        if cols[x]:
            d = x
            while x < w and cols[x]:
                x += 1
            out.append((d, [row[d:x] for row in img]))
        else:
            x += 1
    return out


def applique_sous_titre(rom, a, version):
    bloc, carte, texte = SOUS[version]
    img, rels = sous_titre(a, version)
    ls = lettres16(img)
    mot = "MATT'SVERSION" if version == 'matt' else "BECKY'SVERSION"
    assert len(ls) == len(mot), (len(ls), mot)
    g = {}
    for (x, gl), c in zip(ls, mot):
        g.setdefault(c, gl)
    gap = ls[1][0] - (ls[0][0] + len(ls[0][1][0]))       # espacement d'origine
    espace = ls[mot.index('V')][0] - (ls[mot.index('V') - 1][0] + len(ls[mot.index('V') - 1][1][0]))
    rangee = [[] for _ in range(16)]
    for k, c in enumerate(texte):
        if c == ' ':
            for y in range(16):
                rangee[y] += [0] * (espace - gap)
            continue
        for y in range(16):
            rangee[y] += g[c][y] + [0] * gap
    w = len(rangee[0]) - gap
    assert w <= 160 - 16, w
    x0 = ((160 - w) // 2) & ~0       # centré
    full = [[0] * 160 for _ in range(16)]
    for y in range(16):
        full[y][x0:x0 + w] = rangee[y][:w]
    libres = list(rels)
    vus = {}
    for r in (4, 5):
        for c in range(20):
            t = [row[c * 8:c * 8 + 8] for row in full[(r - 4) * 8:(r - 4) * 8 + 8]]
            p = carte + (r * 32 + c) * 2
            if not any(any(row) for row in t):
                rom[p:p + 2] = b'\0\0'
                continue
            b = code_tuile(t)
            if b not in vus:
                rel = libres.pop(0)
                vus[b] = rel
                rom[bloc + 16 * rel:bloc + 16 * rel + 16] = b
            rom[p:p + 2] = (0x2200 | vus[b]).to_bytes(2, 'little')
    return len(vus), len(rels)


# ---- mini-jeu : « Time » (4 tuiles en clair 0xB03E8) -> « Temps » ----
TEMPS = 0xB03E8
_G = {'T': ['######', '..#...', '..#...', '..#...', '..#...', '..#...', '..#...'],
      'e': ['', '', '.##.', '#..#', '####', '#...', '.###'],
      'm': ['', '', '####.', '#.#.#', '#.#.#', '#.#.#', '#.#.#'],
      'p': ['', '', '###.', '#..#', '#..#', '###.', '#...'],
      's': ['', '', '.###', '#...', '.##.', '...#', '###.']}


def applique_temps(rom):
    img = [[0] * 32 for _ in range(8)]
    x = 0
    for c in 'Temps':
        g = _G[c]
        w = max(len(l) for l in g)
        for k, l in enumerate(g):
            for i, ch in enumerate(l):
                if ch == '#':
                    img[1 + k][x + i] = 3
        for y in range(8):                      # ombre à droite
            for i in range(w + 1):
                if x + i < 32 and img[y][x + i] == 0 and i > 0 and img[y][x + i - 1] == 3:
                    img[y][x + i] = 2
        x += w + 2
    assert x - 1 <= 32 + 1, x
    for t in range(4):
        rom[TEMPS + 16 * t:TEMPS + 16 * t + 16] = code_tuile([row[8 * t:8 * t + 8] for row in img])
