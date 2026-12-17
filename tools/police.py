"""Glyphes français dans les emplacements kana inutilisés de la police 8x8 (0x36162 + code*16, 2 bpp,
encre = 3). Les minuscules occupent les lignes 2-6 : accents en lignes 0-1."""

BASE = 0x36162
ENCRE = 3


def lit(a, code):
    g = a[BASE + code * 16:BASE + code * 16 + 16]
    m = []
    for y in range(8):
        w = g[2 * y] | g[2 * y + 1] << 8
        m.append(''.join('#' if (w >> (14 - 2 * x)) & 3 else ' ' for x in range(8)))
    return m


def code_glyphe(m):
    b = bytearray()
    for ligne in m:
        ligne = (ligne + ' ' * 8)[:8]
        w = 0
        for x, c in enumerate(ligne):
            if c != ' ':
                w |= ENCRE << (14 - 2 * x)
        b += bytes([w & 0xFF, w >> 8])
    return bytes(b)


AIGU = ['     #  ', '    #   ']
GRAVE = ['  #     ', '   #    ']
CIRC = ['   ##   ', '  #  #  ']
TREMA = ['        ', '  #  #  ']


def _dessus(a, base, acc):
    m = lit(a, ord(base))
    return acc + m[2:]


def _a_compact(a):
    m = lit(a, ord('a'))           # lignes 1-6 ; on retire la ligne 4 (doublon)
    corps = [m[1], m[2], m[3], m[5], m[6]]
    return corps


def glyphes(a):
    """{caractère: matrice 8 lignes}"""
    g = {}
    for c, acc in (('é', AIGU), ('è', GRAVE), ('ê', CIRC), ('ë', TREMA)):
        g[c] = _dessus(a, 'e', acc)
    for c, acc in (('ô', CIRC), ('ö', TREMA)):
        g[c] = _dessus(a, 'o', acc)
    for c, acc in (('ù', GRAVE), ('û', CIRC), ('ü', TREMA)):
        g[c] = _dessus(a, 'u', acc)
    ac = _a_compact(a)
    for c, acc in (('à', GRAVE), ('â', CIRC), ('ä', TREMA)):
        g[c] = acc + ac + ['        ']
    i = lit(a, ord('i'))
    g['î'] = ['    #   ', '   # #  ', '        '] + i[3:]
    g['ï'] = ['        ', '   # #  ', '        '] + i[3:]
    c = lit(a, ord('c'))
    g['ç'] = c[:7] + ['   ##   ']
    g['œ'] = ['        ', '        ', ' ## ##  ', '#  #  # ', '#  #### ', '#  #    ', ' ## ### ', '        ']
    g['«'] = ['        ', '        ', '  #  #  ', ' #  #   ', '#  #    ', ' #  #   ', '  #  #  ', '        ']
    g['»'] = ['        ', '        ', '#  #    ', ' #  #   ', '  #  #  ', ' #  #   ', '#  #    ', '        ']
    # majuscules : corps sur 6 lignes (1-6, même ligne de base que la police), accent sur 1 ligne
    # (ligne 0). L'ancien corps de 5 lignes ressemblait à une minuscule (ÉQUIPER lu « éQUIPER »).
    A1, G1, C1 = ['     ## '], ['  ##    '], ['   ##   ']        # aigu, grave, circonflexe
    E6 = [' ###### ', ' #      ', ' #####  ', ' #      ', ' #      ', ' ###### ']
    A6 = ['  ####  ', ' #    # ', ' #    # ', ' ###### ', ' #    # ', ' #    # ']
    O6 = ['  ####  ', ' #    # ', ' #    # ', ' #    # ', ' #    # ', '  ####  ']
    I6 = ['  ###   ', '   #    ', '   #    ', '   #    ', '   #    ', '  ###   ']
    U6 = [' #    # ', ' #    # ', ' #    # ', ' #    # ', ' #    # ', '  ####  ']
    for c, acc, corps in (('É', A1, E6), ('È', G1, E6), ('Ê', C1, E6), ('À', G1, A6), ('Â', C1, A6),
                          ('Ô', C1, O6), ('Î', C1, I6), ('Ù', G1, U6), ('Û', C1, U6)):
        g[c] = acc + corps + ['        ']
    C = lit(a, ord('C'))
    g['Ç'] = C[:7] + ['   ##   ']
    return g


# codes attribués (rangée 0xA0-0xBF de la police : katakana demi-largeur, inutilisés en anglais)
ORDRE = 'éèêëàâäîïôöùûüçœ«»ÉÈÊÀÂÇÔÎÙÛ'
CODES = {c: 0xA0 + k for k, c in enumerate(ORDRE)}


def applique(rom):
    """rom : bytearray ; écrit les glyphes FR."""
    g = glyphes(rom)
    for c, k in CODES.items():
        rom[BASE + k * 16:BASE + k * 16 + 16] = code_glyphe(g[c])
    return rom


SYSFONT = 0x17408      # fichier : `ld RW3,5 ; ld RA3,3 ; jr` (8 octets) = VECT_SYSFONTSET du jeu


def crochet_menus(rom, ici):
    """Les menus écrivent le code du caractère comme numéro de tuile : tuiles 0-255 = police BIOS
    (kana en 0xA0+). Après chaque SYSFONTSET, on recopie nos glyphes dans les tuiles 0xA0.. .
    ici : emplacement fichier (puce 2) du crochet."""
    n = len(CODES) * 16
    src = 0x200000 + BASE + 0xA0 * 16
    code = bytes([0xC7, 0x31, 0xAD, 0xC7, 0x30, 0xAB,       # ld RW3,5 ; ld RA3,3
                  0x1D, 0x86, 0x2A, 0x23,                   # call 0x232A86 (appel BIOS)
                  0x3A, 0x3B, 0x39])                         # push XDE, XHL, XBC
    code += b'\x42' + (0xAA00).to_bytes(4, 'little')       # ld XDE, 0xAA00 (tuile 0xA0)
    code += b'\x43' + src.to_bytes(4, 'little')            # ld XHL, glyphes FR
    code += b'\x31' + n.to_bytes(2, 'little')              # ld BC, n
    code += bytes([0x83, 0x11, 0x59, 0x5B, 0x5A, 0x0E])    # ldir ; pop XBC, XHL, XDE ; ret
    rom[ici:ici + len(code)] = code
    cpu = ici + 0x600000
    assert rom[SYSFONT:SYSFONT + 8] == bytes.fromhex('c731adc730ab68e3')
    rom[SYSFONT:SYSFONT + 8] = b'\x1b' + cpu.to_bytes(3, 'little') + b'\0\0\0\0'
    return ici + len(code)
