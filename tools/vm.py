"""Dive Alert : machine à script (interpréteur 0x201CB3, table des sections 0x235216).

Section = base 32 bits (table id + pointeur, 27 entrées, 5 octets) ; compteur 16 bits relatif
à la base. var0 = compteur au début de l'instruction (appel = var13 = var0 + n ; push ; saut).
Opcodes et tailles d'opérandes (octets après l'opcode) :
  0A-0F, 17, 18, 35 : 4   (variables / comparaisons)
  10 jmp, 11 jz, 12 jnz, 13 jge, 14 jlt : 2 (décalage ABSOLU dans la section)
  15, 16, 1E, 21, 32, 33, 34 : 2   (21/34 = saut vers la valeur d'une variable)
  1F : 0 (fin)   20 off : texte copié (bloc [long16][octets] à base+off)
  64 off : affiche le bloc texte base+off ; 66, 67 : 2 ; 65, 68-7B : 0 ; 7C xx : bloc conditionnel
  (balayage octet par octet jusqu'à 7D/7E en sautant les opérandes de 64 et 7F)
  7D, 7E : 0 ; 7F : 2 ; 80 : 0 ; 81 : 2 ; 82-85 : 0 ; 86 : 2 ; 87 sid : appel de section.
"""
import os

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(ICI), 'out')

TAILLE = {}
for o in (0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x17, 0x18, 0x35):
    TAILLE[o] = 4
for o in (0x10, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x1E, 0x20, 0x21, 0x32, 0x33, 0x34):
    TAILLE[o] = 2
TAILLE[0x1F] = 0
for o in range(0x64, 0x88):
    TAILLE[o] = 0
for o in (0x64, 0x66, 0x67, 0x7C, 0x7F, 0x81, 0x86, 0x87):
    TAILLE[o] = 2
SAUTS = (0x10, 0x11, 0x12, 0x13, 0x14)
FIN = (0x10, 0x1F, 0x21, 0x34, 0x87)
TEXTE = (0x20, 0x64)
TABLE = 0x35216       # fichier : id, pointeur 32 bits ; 27 entrées


def rom(chemin):
    return open(chemin, 'rb').read()


def sections(a, table=TABLE, n=27):
    s = []
    for k in range(n):
        i = table + 5 * k
        s.append((a[i], int.from_bytes(a[i + 1:i + 5], 'little') - 0x200000))
    return s


def bornes(a, table=TABLE, n=27):
    """{id: (début_fichier, fin_fichier)} : fin = section suivante ou zéros de fin de fichier."""
    s = sections(a, table, n)
    debuts = sorted(p for _, p in s)
    r = {}
    for sid, p in s:
        suiv = [d for d in debuts if d > p]
        fin = suiv[0] if suiv else len(a)
        # couper le bourrage final (zéros) qui précède la section suivante
        k = fin
        while k > p and a[k - 1] == 0:
            k -= 1
        # bloc 0x1000 : si la fin dépasse une grande zone de zéros, on s'arrête avant
        r[sid] = (p, fin)
    return r


def analyse(a, base, fin, tolerant=False):
    """Descente récursive. Renvoie (instrs {off: (op, opérande_bytes)}, textes {off_bloc: [refs]})."""
    instrs = {}
    textes = {}
    a_voir = [0]
    vus = set()
    while a_voir:
        pc = a_voir.pop()
        while True:
            if pc in vus:
                break
            if base + pc >= fin:
                raise ValueError('hors section %x' % pc)
            op = a[base + pc]
            if op not in TAILLE:
                if tolerant:
                    break
                raise ValueError('opcode %02x inconnu en %x (section %x)' % (op, pc, base))
            n = TAILLE[op]
            arg = a[base + pc + 1:base + pc + 1 + n]
            vus.add(pc)
            instrs[pc] = (op, arg)
            v = int.from_bytes(arg[:2], 'little') if n >= 2 else None
            if op in TEXTE:
                textes.setdefault(v, []).append(pc)
            if op in SAUTS:
                a_voir.append(v)
            # appel : 0D r 00 00 00 ; 0A r 00 n 00  -> retour en pc + n
            if op == 0x0A and pc - 5 in instrs and instrs[pc - 5][0] == 0x0D \
                    and instrs[pc - 5][1][2:4] == b'\0\0' and instrs[pc - 5][1][:2] == arg[:2]:
                a_voir.append(pc - 5 + int.from_bytes(arg[2:4], 'little'))
            if op == 0x7C:
                # bloc conditionnel : le balayage passe octet par octet ; on continue le flux
                pass
            if op in FIN:
                break
            pc += 1 + n
    return instrs, textes


def bloc(a, base, off):
    n = int.from_bytes(a[base + off:base + off + 2], 'little')
    return a[base + off + 2:base + off + 2 + n]


if __name__ == '__main__':
    import sys
    a = rom(sys.argv[1])
    tot = 0
    for sid, (p, fin) in sorted(bornes(a).items(), key=lambda x: x[1][0]):
        try:
            ins, tx = analyse(a, p, fin)
        except ValueError as e:
            print('%02x %06x ERREUR %s' % (sid, p, e))
            continue
        code = sum(1 + len(x[1]) for x in ins.values())
        txt = sum(2 + len(bloc(a, p, o)) for o in tx)
        tot += len(tx)
        print('%02x %06x-%06x taille %5x code %5x textes %4d (%5x octets) max %d' % (
            sid, p, fin, fin - p, code, len(tx), txt, max([len(bloc(a, p, o)) for o in tx] or [0])))
    print('total blocs', tot)
