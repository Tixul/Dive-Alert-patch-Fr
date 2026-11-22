"""Construit la ROM traduite de Dive Alert (base : ROM US/Europe « Matt » ou « Becky », non modifiée).

    python tools/build.py --rom ROM_US [--lang fr] [--ips]   ->  out/<code>_matt|becky.ngc (+ .ips)

Script : chaque section (27) est recopiée sur la puce 2 (fichier 0x200000 = CPU 0x800000) ; le code
garde ses décalages ; les blocs de texte traduits prennent la place des blocs anglais libérés
(et la fin de la fenêtre de 64 Kio). Un bloc français de plus de 300 octets (tampon 0x4838) est
découpé en plusieurs blocs : `64 off` devient `10 T` et T = `64 o1 64 o2 … 10 retour`.
Bases de section : table 0x235216 (id + pointeur) et 25 `ld XWA, base` (0x21528A…).
Traductions : lang/<code>/lot_NN_<code>.tsv (cle <TAB> texte) ; clé = section:décalage du bloc anglais ;
interface : lang/<code>/hors*.tsv (tools/hors.py) ; graphismes : titre.py, legendes.py, prologue.py.
"""
import os
import sys
import glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vm       # noqa: E402
import police   # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LARGEUR = 12
LIGNES = 4          # lignes par page (la fenêtre en montre 3 et défile)
TAMPON = 300        # 0x4838..0x4963
NOM = 8             # largeur comptée pour {HEROS} / {NOM8}
INTERDITS = (0x64, 0x7D, 0x7E, 0x7F)   # octets interdits dans un décalage de saut (balayage des blocs 7C)

CODES = {'{HEROS}': b'@\x06\x00', '{NOM8}': b'@\x08\x00', '{L}': b'@\x09\x00', '{/L}': b'@\x0a\x00'}
for _k in range(6):
    CODES['{E%d}' % _k] = bytes([0x40, 0xD0 + _k, 0x07])
REMPLACE = {'’': "'", '‘': "'", '“': '"', '”': '"', '–': '-', '—': '-', ' ': ' ', 'Œ': 'Oe'}


def car(c):
    if c in police.CODES:
        return bytes([police.CODES[c]])
    if c == '…':
        return b'\x01'
    o = ord(c)
    if 0x20 <= o < 0x7F and c != '@':
        return bytes([o])
    raise ValueError('caractère non codable : %r' % c)


def jetons(s):
    """'texte {E1} mot' -> liste de (jeton, largeur, octets)."""
    out = []
    i = 0
    while i < len(s):
        if s[i] == '{':
            j = s.index('}', i)
            t = s[i:j + 1]
            if t not in CODES:
                raise ValueError('code inconnu %s' % t)
            out.append((t, NOM if t in ('{HEROS}', '{NOM8}') else 0, CODES[t]))
            i = j + 1
        else:
            c = REMPLACE.get(s[i], s[i])
            b = b''.join(car(x) for x in c)
            out.append((c, len(c), b))
            i += 1
    return out


def coupe_lignes(page):
    """Texte d'une page -> liste de lignes (listes de jetons), largeur <= 12.
    '|' force un retour à la ligne."""
    lignes = []
    for para in page.split('|'):
        mots = []
        cur = []
        for t in jetons(para.strip()):
            if t[0] == ' ':
                if cur:
                    mots.append(cur)
                    cur = []
            else:
                cur.append(t)
        if cur:
            mots.append(cur)
        # ponctuation française : « ? ! : ; » collés au mot précédent, « collé au suivant
        colles = []
        for m in mots:
            if colles and m[0][0] in '?!:;»' and all(t[0] in '?!:;».…' for t in m):
                colles[-1] = colles[-1] + [('\x00', 1, b' ')] + m
            elif colles and colles[-1][-1][0] == '«' and len(colles[-1]) == 1:
                colles[-1] = colles[-1] + [('\x00', 1, b' ')] + m
            else:
                colles.append(m)
        # groupe collé trop long pour une ligne : on retire l'espace insécable ajoutée
        mots = [[t for t in m if t[0] != '\x00'] if sum(t[1] for t in m) > LARGEUR else m for m in colles]
        ligne = []
        larg = 0
        for m in mots:
            lm = sum(t[1] for t in m)
            if ligne and larg + 1 + lm <= LARGEUR:
                ligne.append((' ', 1, b' '))
                ligne += m
                larg += 1 + lm
            elif not ligne and lm <= LARGEUR:
                ligne = list(m)
                larg = lm
            else:
                if ligne:
                    lignes.append(ligne)
                ligne = []
                larg = 0
                # mot trop long : coupure dure
                for t in m:
                    if larg + t[1] > LARGEUR:
                        lignes.append(ligne)
                        ligne = []
                        larg = 0
                    ligne.append(t)
                    larg += t[1]
        lignes.append(ligne)
    return lignes


def encode(fr, entete):
    """Texte FR (pages séparées par ' // ') -> liste de blocs (octets sans longueur), chacun <= TAMPON.
    entete : octets du portrait (@98 08 xx yy @01 00) ou b''."""
    pages = []
    for p in fr.split('//'):
        p = p.strip()
        if not p:
            continue
        ls = coupe_lignes(p)
        for k in range(0, len(ls), LIGNES):
            corps = b''
            for ligne in ls[k:k + LIGNES]:
                corps += b''.join(t[2] for t in ligne) + b'@\x00\x00'
            pages.append(corps + b'@\x05\x00@\x04\x00')
    blocs = []
    cur = entete
    for pg in pages:
        if len(cur) + len(pg) + 1 > TAMPON and cur not in (b'', entete):
            blocs.append(cur + b'\x00')
            cur = b''
        if len(cur) + len(pg) + 1 > TAMPON:
            raise ValueError('page trop longue (%d octets) : %r' % (len(pg), fr[:60]))
        cur += pg
    blocs.append(cur + b'\x00')
    return blocs


def entete_de(b):
    """Portrait du bloc anglais (à recopier)."""
    if b[:3] == b'@\x98\x08':
        e = b[:5]
        if b[5:8] == b'@\x01\x00':
            e += b[5:8]
        return e
    if b[:3] == b'@\x01\x00':
        return b[:3]
    return b''


def lit_traductions(code='fr'):
    tr = {}
    fichiers = sorted(glob.glob(os.path.join(RACINE, 'lang', code, 'lot_*_%s.tsv' % code)))
    for f in fichiers:
        for n, ligne in enumerate(open(f, encoding='utf-8')):
            ligne = ligne.rstrip('\n')
            if not ligne or ligne.startswith('#'):
                continue
            c = ligne.split('\t')
            if len(c) < 2 or not c[1].strip():
                continue
            tr[c[0]] = c[1].strip()
    return tr


def doublons(a, tr):
    """Blocs au texte anglais identique : même traduction que la 1re occurrence traduite."""
    par_texte = {}
    cles = []
    for sid, (p, fin) in sorted(vm.bornes(a).items(), key=lambda x: x[1][0]):
        ins, tx = vm.analyse(a, p, fin)
        vus = set()
        for k in sorted(ins):
            op, arg = ins[k]
            if op in vm.TEXTE:
                o = int.from_bytes(arg, 'little')
                if o not in vus:
                    vus.add(o)
                    cles.append(('%02x:%04x' % (sid, o), bytes(vm.bloc(a, p, o))))
    for cle, b in cles:
        if cle in tr and b not in par_texte:
            par_texte[b] = tr[cle]
    for cle, b in cles:
        if cle not in tr and b in par_texte:
            tr[cle] = par_texte[b]
    return tr


class Section:
    def __init__(self, a, sid, p, fin):
        self.sid = sid
        self.p = p
        self.ins, self.tx = vm.analyse(a, p, fin)
        fin_util = 0
        for k, (op, arg) in self.ins.items():
            fin_util = max(fin_util, k + 1 + len(arg))
        for o in self.tx:
            fin_util = max(fin_util, o + 2 + len(vm.bloc(a, p, o)))
        # section plus grande que la fenêtre de 64 Kio (0x1A, jusqu'à la fin de la puce 1) : partie utile
        self.L = fin_util if fin - p > 0x10000 else max(fin - p, fin_util)
        self.L = min(self.L, 0x10000)
        self.data = bytearray(a[p:p + self.L])
        self.libre = []          # [debut, fin)

    def libere(self, o):
        n = 2 + int.from_bytes(self.data[o:o + 2], 'little')
        self.libre.append([o, o + n])

    def prepare(self):
        self.libre.sort()
        fus = []
        for d, f in self.libre:
            if fus and d <= fus[-1][1]:
                fus[-1][1] = max(fus[-1][1], f)
            else:
                fus.append([d, f])
        fus.append([self.L, 0x10000])
        self.libre = fus
        for d, f in fus[:-1]:
            self.data[d:f] = b'\0' * (f - d)

    def alloue(self, n, saut=False):
        for z in self.libre:
            d = z[0]
            while saut and d + n <= z[1] and (d & 0xFF in INTERDITS or d >> 8 in INTERDITS):
                d += 1
            if d + n <= z[1]:
                if d > z[0]:
                    pass      # octets sautés perdus
                z[0] = d + n
                if d + n > len(self.data):
                    self.data += b'\0' * (d + n - len(self.data))
                return d
        raise ValueError('section %02x pleine' % self.sid)


def construit(base_rom, tr, rapport=None):
    a = bytes(base_rom)
    rom = bytearray(a) + bytearray(b'\xff' * (0x400000 - len(a)))
    police.applique(rom)
    bornes = vm.bornes(a)
    police.crochet_menus(rom, 0x200000)
    puce2 = 0x200100
    nouv = {}
    stats = {'blocs': 0, 'decoupes': 0, 'manquants': 0}
    for sid in sorted(bornes, key=lambda s: bornes[s][0]):
        p, fin = bornes[sid]
        s = Section(a, sid, p, fin)
        a_faire = []
        for o in s.tx:
            cle = '%02x:%04x' % (sid, o)
            if cle in tr:
                b = vm.bloc(a, p, o)
                blocs = encode(tr[cle], entete_de(b))
                a_faire.append((o, blocs))
                s.libere(o)
            else:
                stats['manquants'] += 1
        s.prepare()
        # gros blocs d'abord
        place = {}
        for o, blocs in sorted(a_faire, key=lambda x: -sum(len(b) for b in x[1])):
            offs = []
            for b in blocs:
                d = s.alloue(2 + len(b))
                s.data[d:d + 2] = len(b).to_bytes(2, 'little')
                s.data[d + 2:d + 2 + len(b)] = b
                offs.append(d)
            place[o] = offs
            stats['blocs'] += 1
        for k, (op, arg) in sorted(s.ins.items()):
            if op not in vm.TEXTE:
                continue
            o = int.from_bytes(arg, 'little')
            if o not in place:
                continue
            offs = place[o]
            if len(offs) == 1:
                s.data[k + 1:k + 3] = offs[0].to_bytes(2, 'little')
                continue
            if op != 0x64:
                raise ValueError('bloc 0x20 trop long %02x:%04x' % (sid, o))
            stats['decoupes'] += 1
            tramp = b''.join(b'\x64' + x.to_bytes(2, 'little') for x in offs) + b'\x10' + (k + 3).to_bytes(2, 'little')
            t = s.alloue(len(tramp), saut=True)
            s.data[t:t + len(tramp)] = tramp
            s.data[k:k + 3] = b'\x10' + t.to_bytes(2, 'little')
        # copie sur la puce 2
        rom[puce2:puce2 + len(s.data)] = s.data
        nouv[p] = puce2
        if rapport is not None:
            rapport.append('%02x : %06x -> %06x, %5x octets' % (sid, p, puce2, len(s.data)))
        puce2 = (puce2 + len(s.data) + 15) & ~15
    # repointage
    for k in range(27):
        i = vm.TABLE + 5 * k
        v = int.from_bytes(rom[i + 1:i + 5], 'little') - 0x200000
        rom[i + 1:i + 5] = (nouv[v] + 0x600000).to_bytes(4, 'little')
    for i in range(0, 0x36000 - 4):
        if rom[i - 1] == 0x40 and int.from_bytes(a[i:i + 4], 'little') - 0x200000 in nouv:
            rom[i:i + 4] = (nouv[int.from_bytes(a[i:i + 4], 'little') - 0x200000] + 0x600000).to_bytes(4, 'little')
    import hors
    puce2, rh = hors.applique(rom, a, puce2)
    if rapport is not None:
        rapport.extend(rh)
    import titre
    puce2 = titre.applique(rom, a, (puce2 + 15) & ~15)
    titre.applique_sous_titre(rom, a, 'matt')
    titre.applique_sous_titre(rom, a, 'becky')
    titre.applique_temps(rom)
    import legendes
    legendes.applique(rom, a)
    import prologue
    puce2 = prologue.applique(rom, a, (puce2 + 15) & ~15)
    stats['fin_puce2'] = puce2
    return rom, stats


ROMS = {0xEF75081B: 'matt', 0x83DB5772: 'becky'}     # CRC32, zone des sauvegardes vierge
SAUVEGARDE = (0x1E0000, 0x200000)


def charge_rom(chemin):
    import zlib
    a = bytearray(open(chemin, 'rb').read())
    if len(a) != 0x200000:
        sys.exit('ROM de taille inattendue (%d octets) : il faut la ROM américaine/européenne d\'origine.' % len(a))
    a[SAUVEGARDE[0]:SAUVEGARDE[1]] = b'\xff' * (SAUVEGARDE[1] - SAUVEGARDE[0])
    crc = zlib.crc32(a) & 0xFFFFFFFF
    if crc not in ROMS:
        sys.exit('ROM non reconnue (CRC32 %08X après effacement des sauvegardes) : il faut « Dive Alert - '
                 'Matt\'s Version (USA, Europe) » ou « Becky\'s Version », non modifiée.' % crc)
    return bytes(a), ROMS[crc]


def principal():
    """python tools/build.py --rom ROM_US [--lang fr] [--ips]  ->  out/<code>_<version>.ngc (+ .ips)"""
    if '--rom' not in sys.argv:
        sys.exit(principal.__doc__)
    base, version = charge_rom(sys.argv[sys.argv.index('--rom') + 1])
    code = sys.argv[sys.argv.index('--lang') + 1] if '--lang' in sys.argv else 'fr'
    import hors
    hors.DOSSIER = os.path.join(RACINE, 'lang', code)
    tr = doublons(base, lit_traductions(code))
    rap = []
    rom, st = construit(base, tr, rap)
    os.makedirs(os.path.join(RACINE, 'out'), exist_ok=True)
    sortie = os.path.join(RACINE, 'out', '%s_%s.ngc' % (code, version))
    open(sortie, 'wb').write(rom)
    print(st)
    print(sortie)
    if '--ips' in sys.argv:
        import ips
        p = ips.fabrique(base, bytes(rom))
        assert ips.applique(base, p) == bytes(rom), 'patch IPS incorrect'
        f = sortie[:-4] + '.ips'
        open(f, 'wb').write(p)
        print(f, '(vérifié)')


if __name__ == '__main__':
    principal()
