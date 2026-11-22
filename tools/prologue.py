"""Prologue défilant (6 pages) : table 0x39206 (par page : tuiles 32 bits, carte 32 bits).
Tuiles : 0x960 octets (150) copiées en tuile 0x100 ; carte 20x12 (pas 32 mots) en plan 0, y=19, base 0x100."""
TABLE = 0x39206


def pages(a, table=TABLE):
    out = []
    for k in range(6):
        t = int.from_bytes(a[table + 8 * k:table + 8 * k + 4], 'little') - 0x200000
        c = int.from_bytes(a[table + 8 * k + 4:table + 8 * k + 8], 'little') - 0x200000
        out.append((t, c))
    return out


def image(a, t, c):
    img = [[0] * 160 for _ in range(96)]
    for r in range(12):
        for col in range(20):
            w = int.from_bytes(a[c + (r * 32 + col) * 2:c + (r * 32 + col) * 2 + 2], 'little')
            rel = w & 0x1FF
            g = a[t + 16 * rel:t + 16 * rel + 16]
            for y in range(8):
                v = g[2 * y] | g[2 * y + 1] << 8
                for x in range(8):
                    p = (v >> (14 - 2 * x)) & 3
                    if w & 0x8000:
                        xx = 7 - x
                    else:
                        xx = x
                    img[r * 8 + y][col * 8 + xx] = p
    return img


# Lettres de la police du prologue d'origine : (page, haut de ligne, x0, x1) dans l'image reconstituée de la
# page (prologue.image). Les glyphes sont relus dans VOTRE ROM ; aucun texte du jeu n'est stocké ici.
POSITIONS = {
    "'": (4, 72, 68, 69),
    ',': (2, 20, 117, 118),
    '.': (0, 40, 135, 136),
    'B': (0, 18, 86, 92),
    'C': (0, 29, 87, 93),
    'E': (0, 79, 110, 115),
    'I': (0, 8, 19, 20),
    'L': (5, 62, 17, 22),
    'M': (0, 29, 113, 120),
    'O': (5, 18, 29, 35),
    'S': (0, 18, 59, 64),
    'a': (0, 8, 50, 54),
    'b': (0, 40, 81, 85),
    'c': (0, 29, 16, 21),
    'd': (0, 8, 62, 66),
    'e': (0, 8, 38, 42),
    'f': (0, 8, 45, 49),
    'g': (2, 48, 81, 85),
    'h': (0, 8, 33, 37),
    'i': (0, 8, 67, 68),
    'j': (0, 29, 126, 127),
    'k': (4, 39, 25, 30),
    'l': (0, 29, 47, 48),
    'm': (1, 54, 73, 80),
    'n': (0, 8, 21, 25),
    'o': (0, 29, 22, 27),
    'p': (0, 40, 60, 64),
    'r': (0, 8, 55, 58),
    's': (0, 8, 69, 73),
    't': (0, 8, 29, 32),
    'u': (0, 18, 73, 77),
    'v': (1, 43, 34, 39),
    'w': (4, 39, 67, 73),
    'x': (0, 40, 54, 59),
    'y': (0, 40, 88, 93),
    'z': (3, 38, 44, 48),
}


def bandes(img):
    rows = [any(img[y]) for y in range(len(img))]
    out = []
    y = 0
    while y < len(img):
        if rows[y]:
            d = y
            while y < len(img) and rows[y]:
                y += 1
            out.append((d, y))
        else:
            y += 1
    return out


def segments(img, d):
    cols = [any(img[yy][x] for yy in range(d, d + 8)) for x in range(160)]
    segs = []
    x = 0
    while x < 160:
        if cols[x]:
            s = x
            while x < 160 and cols[x]:
                x += 1
            segs.append((s, x))
        else:
            x += 1
    return segs


def glyphes_en(a):
    """{car: matrice 8 x w} relus dans les pages d'origine aux positions connues."""
    imgs = [image(a, t, c) for t, c in pages(a)]
    return {ch: [imgs[k][d + y][x0:x1] for y in range(8)] for ch, (k, d, x0, x1) in POSITIONS.items()}


def _m(lignes):
    return [[1 if c == '#' else 0 for c in l] for l in lignes]


DESSINS = {
    'q': ['....', '....', '.###', '#..#', '#..#', '.###', '...#', '...#'],
    'g': ['....', '....', '.###', '#..#', '#..#', '.###', '...#', '.##.'],
    'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.', '.....'],
    'G': ['.####', '#....', '#....', '#..##', '#...#', '#...#', '.###.', '.....'],
    '-': ['...', '...', '...', '...', '###', '...', '...', '...'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '.....'],
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#', '.....'],
    'À': ['.#...', '..#..', '.###.', '#...#', '#####', '#...#', '#...#', '.....'],
    'é': ['..#.', '.#..', '.##.', '#..#', '####', '#...', '.###', '....'],
    'è': ['.#..', '..#.', '.##.', '#..#', '####', '#...', '.###', '....'],
    'ê': ['.##.', '#..#', '.##.', '#..#', '####', '#...', '.###', '....'],
    'à': ['.#..', '..#.', '.##.', '#..#', '.###', '#..#', '.###', '....'],
    'â': ['.##.', '#..#', '.##.', '#..#', '.###', '#..#', '.###', '....'],
    'ç': ['....', '....', '.###', '#...', '#...', '#...', '.###', '..#.'],
    'î': ['.#.', '#.#', '.#.', '.#.', '.#.', '.#.', '.#.', '...'],
    'ô': ['.##.', '#..#', '.##.', '#..#', '#..#', '#..#', '.##.', '....'],
    'û': ['.##.', '#..#', '#..#', '#..#', '#..#', '#..#', '.###', '....'],
    'ù': ['.#..', '..#.', '#..#', '#..#', '#..#', '#..#', '.###', '....'],
}
TEXTE_FR = [
    ["Dans un futur lointain, l'étoile", "Sirius B, dans la constellation", "du Grand Chien, a explosé",
     "sans raison connue.", "", "Le souffle de l'explosion a", "balayé la galaxie et dévasté",
     "la Terre."],
    ["Toutes les grandes villes de", "la Terre ont été vaporisées,", "et des milliards de vies",
     "humaines ont été perdues."],
    ["Les séismes ont presque", "déchiré la Terre, et les deux", "calottes polaires ont fondu,", "",
     "noyant la plupart des terres", "et les rendant hostiles aux", "rares survivants."],
    ["En récupérant les restes de", "leur civilisation avancée,", "les survivants ont réussi à",
     "construire une flotte de", "petits sous-marins."],
    ["À bord de ces sous-marins, ils", "ont quitté la terre ferme pour", "chercher une vie nouvelle dans",
     "l'immense océan qui couvre", "désormais presque toute la", "surface de la Terre."],
    ["Cent ans ont passé depuis", "l'explosion de Sirius B.", "", "La vie n'est plus ce que",
     "c'était."]]
ESPACE = 3
INTER = 1


def police(a):
    g = glyphes_en(a)
    for k, v in DESSINS.items():
        g[k] = _m(v)
    return g


def largeur(g, s):
    return sum((ESPACE if c == ' ' else len(g[c][0])) for c in s) + INTER * (len(s) - 1)


def compose(g, lignes, pas=11):
    img = [[0] * 160 for _ in range(96)]
    hs = [pas if l else pas // 2 for l in lignes]
    tot = sum(hs) - (pas - 8)
    y = (96 - tot) // 2
    for l, h in zip(lignes, hs):
        if l:
            w = largeur(g, l)
            assert w <= 156, (l, w)
            x = (160 - w) // 2
            for c in l:
                if c == ' ':
                    x += ESPACE + INTER
                    continue
                gl = g[c]
                for yy in range(8):
                    for xx, v in enumerate(gl[yy]):
                        if v:
                            img[y + yy][x + xx] = 1
                x += len(gl[0]) + INTER
        y += h
    return img


def tuiles(img):
    """-> (liste de tuiles 16 octets, index 0 = vide ; carte 12x20 d'indices)."""
    ts = [bytes(16)]
    idx = {bytes(16): 0}
    carte = []
    for r in range(12):
        lig = []
        for c in range(20):
            b = bytearray()
            for y in range(8):
                w = 0
                for x in range(8):
                    w |= img[r * 8 + y][c * 8 + x] << (14 - 2 * x)
                b += bytes([w & 0xFF, w >> 8])
            b = bytes(b)
            if b not in idx:
                idx[b] = len(ts)
                ts.append(b)
            lig.append(idx[b])
        carte.append(lig)
    return ts, carte


def applique(rom, a, ici):
    """Écrit les 6 pages FR sur la puce 2 à partir de `ici` et repointe la table. Renvoie la fin."""
    g = police(a)
    for k, ls in enumerate(TEXTE_FR):
        best = None
        for pas in (11, 12, 10):
            ts, carte = tuiles(compose(g, ls, pas))
            if best is None or len(ts) < len(best[0]):
                best = (ts, carte)
        ts, carte = best
        assert len(ts) <= 150, (k, len(ts))
        t_old, c_old = pages(a)[k]
        attr = int.from_bytes(a[c_old:c_old + 2], 'little') & 0xFE00
        bloc = b''.join(ts) + bytes(0x960 - 16 * len(ts))
        rom[ici:ici + len(bloc)] = bloc
        t_new = ici
        ici += len(bloc)
        cb = bytearray(32 * 12 * 2)
        for r in range(12):
            for c in range(20):
                cb[(r * 32 + c) * 2:(r * 32 + c) * 2 + 2] = (attr | carte[r][c]).to_bytes(2, 'little')
        rom[ici:ici + len(cb)] = cb
        c_new = ici
        ici += len(cb)
        rom[TABLE + 8 * k:TABLE + 8 * k + 4] = (t_new + 0x600000).to_bytes(4, 'little')
        rom[TABLE + 8 * k + 4:TABLE + 8 * k + 8] = (c_new + 0x600000).to_bytes(4, 'little')
    return ici
