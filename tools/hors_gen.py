"""Messages de mission des Navicoms (0x3CC94-0x401B4) -> lang/fr/hors_fr_gen.tsv

    python tools/hors_gen.py ROM_US

(Génère les 193 messages français à partir de modèles par Navicom ; pour une autre langue, éditez
directement lang/<code>/hors_<code>_gen.tsv ou adaptez les modèles ci-dessous.)
Groupes de 13 cases de 50 octets : Bryce, Chino, Aidan, Chris, Will, Mo-chu, Crissy, Ezra, Hannah,
Sam, Leita, Myala (+ case vide). « Amélioration » (0x3D400) : 13 cases de 100 octets, neutre d'abord."""
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def leita(s):
    """Casse déréglée (comme la VO anglaise), déterministe."""
    out = []
    k = 0
    for c in s:
        if c.isalpha():
            out.append(c.upper() if (k * 7 + len(s)) % 3 == 1 else c.lower())
            k += 1
        else:
            out.append(c)
    return ''.join(out)


# (cible au format « les X » / « le X », pronom) -> 12 répliques
def attaque(x, X):
    """x : complément (« les Automates »), X : sujet en tête de phrase."""
    return ['Dégomme %s !' % x,
            'Allez, on éclate %s, va !' % x,
            'Attaquons %s.' % x,
            'Euh, il faut battre %s.' % x,
            'Veuillez éliminer %s.' % x,
            '%s ! Attaque, miaou !' % X,
            'Vas-y, fonce sur %s !' % x,
            'Détruis %s, allez.' % x,
            'Attaque %s, s\'il te plaît !' % x,
            'On rentre dans %s !' % x,
            leita('aTTacK %s, andiamo !' % x),
            '%s ! Tape fort, dis !' % X]


def acheve(x, X):
    return ['Achève %s !' % x,
            'Finis-moi %s, va !' % x,
            'Finissons-en avec %s.' % x,
            'Euh… achève %s…' % x,
            'Achevez donc %s.' % x,
            'Achève %s, miaou !' % x,
            'Allez, finis %s !' % x,
            'Achève %s.' % x,
            'Achève %s, vite !' % x,
            'On termine %s !' % x,
            leita('fInIsH %s, si !' % x),
            'Finis %s, hein !' % x]


def de(x):
    return ('du ' + x[3:]) if x.startswith('le ') else ('des ' + x[4:]) if x.startswith('les ') else 'de ' + x


POSITION = ['On file au point X !', 'Zou, au point X, va !', 'Allons au point X.',
            'Euh… on va au point X ?', 'Rendez-vous au point X.', 'Point X, miaou !',
            'On va au point X !', 'Direction le point X.', 'Va au point X, s\'il te plaît.',
            'Cap sur le point X !', leita('tO pOinT X, andiamo !'), 'On va au point X, dis ?']
DOMUS = ['Allez, on rentre au Domus !', 'Zou, au Domus, va !', 'Retournons au Domus.',
         'Euh… on rentre au Domus ?', 'Veuillez rejoindre le Domus.', 'Mrrr ! Au Domus, miaou !',
         'On rentre au Domus !', 'Direction le Domus.', 'Rentre au Domus, s\'il te plaît.',
         'Cap sur le Domus !', leita('tO tHe DomUs, bAbY !'), 'On rentre au Domus, dis ?']
SURFACE = ['Remonte en surface !', 'File en surface, va !', 'Remontons à la surface.',
           'Euh… il faut remonter…', 'Regagnez la surface.', 'Surface, vite, miaou !',
           'Vite, remonte !', 'Remonte à la surface !', 'Remonte, s\'il te plaît !',
           'On remonte, vite !', leita('sUrFaCe, pRestO pRestO !'), 'On remonte, dis !']
AMELIO = ['Le SAS passe en classe LV%d.',
          'Trop bien ! Le SAS passe en classe LV%d !', 'Té ! Le SAS passe en classe LV%d !',
          'Le SAS est passé en classe LV%d.', 'Euh… le SAS est en classe LV%d…',
          'Le SAS est désormais en classe LV%d.', 'SAS en classe LV%d, miaou !',
          'Génial ! Le SAS passe en classe LV%d !', 'Le SAS est passé en classe LV%d.',
          'Le SAS est passé en classe LV%d. Bravo !', 'Et hop, SAS en classe LV%d !',
          leita('BrAvO ! SaS iN cLaSsE LV%d !'), 'Le SAS est en classe LV%d, trop fort !']
ARRETE = ['Arrête le Hollandais Volant !', 'Bloque-moi ce Hollandais Volant, va !',
          'Il faut arrêter le Hollandais Volant.', 'Euh, il faut stopper le Hollandais Volant.',
          'Veuillez stopper le Hollandais Volant.', 'Hollandais Volant ! Stoppe-le, miaou !',
          'On arrête le Hollandais Volant !', 'Stoppe le Hollandais Volant.',
          'Arrête le Hollandais Volant, vite !', 'On bloque le Hollandais Volant !',
          leita('sToP tHe Hollandais Volant !'), 'Arrête le Hollandais Volant, dis !']

GROUPES = {  # premier mot-clé anglais -> générateur
    'Domus': DOMUS, 'position': POSITION, 'surface': SURFACE, 'Dutchman': ARRETE,
}


def cible(en):
    if 'Automen' in en:
        return 'les Automates', 'Les Automates'
    if 'Monster' in en or 'MoNstE' in en or 'Mons' in en:
        return 'le monstre marin', 'Le monstre marin'
    if 'amoeba' in en.lower():
        return 'l\'amibe', 'L\'amibe'
    if 'clione' in en.lower() or 'olluSKs' in en:
        return 'les Clione', 'Les Clione'
    if 'Resistance' in en or 'ResIStanCe' in en:
        return 'la Résistance', 'La Résistance'
    return None


def main():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import hors
    L = [(a, s.replace('·', ' ')) for a, c, n, s in hors.extrait(open(sys.argv[1], 'rb').read())
         if 0x3CC94 <= a < 0x3FCA0]
    groupes = []
    cur = []
    for a, s in L:
        if cur and a - cur[-1][0] not in (0x32, 0x64):
            groupes.append(cur)
            cur = []
        if cur and a - cur[-1][0] == 0x64 and a < 0x3D400 or (cur and a - cur[-1][0] == 0x64 and a > 0x3D8B0):
            groupes.append(cur)
            cur = []
        cur.append((a, s))
    groupes.append(cur)
    out = []
    vu_attaque = {}
    for g in groupes:
        en = ' '.join(s for _, s in g)
        if g[0][0] == 0x3D400:
            txt = AMELIO
        else:
            txt = None
            for k, v in GROUPES.items():
                if k.lower() in g[0][1].lower():
                    txt = v
            if txt is None:
                c = cible(en)
                assert c, en[:80]
                # 1er groupe d'une cible = attaque, 2e = achève
                n = vu_attaque.get(c[0], 0)
                vu_attaque[c[0]] = n + 1
                txt = attaque(*c) if n == 0 else acheve(*c)
        assert len(g) == len(txt), (hex(g[0][0]), len(g), len(txt), en[:60])
        for (a, s), t in zip(g, txt):
            out.append('%06x\t~$%s' % (a, t))
    with open(os.path.join(RACINE, 'lang', 'fr', 'hors_fr_gen.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print(len(out), 'messages,', len(groupes), 'groupes')


if __name__ == '__main__':
    main()
