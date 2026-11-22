"""Décodage des blocs de texte du script (EN ASCII, JP kana demi-largeur) en balisage lisible.

Bloc = suite d'octets ; '@' + mot 16 bits = code de contrôle :
  @0000 fin de ligne      -> '|'
  @0005 attente bouton, @0004 effacement (toujours @0005@0004)  -> ' // ' (page)
  @0001 début de texte (après le portrait)  -> supprimé (remis par l'encodeur)
  @0898 + mot  portrait (personnage = octet bas, expression = octet haut) -> {P:xx.yy}
  @07D0..07D5  changement d'expression -> {E0}..{E5}
  @0006 nom du héros -> {HEROS} ; @0008 -> {NOM8}
  @0009 ... @000A  passage lent (souvent des points) -> {L} ... {/L}
  octet 0x01 = glyphe « ... » -> '…'
  octet 00 final = fin du bloc.
"""

KATA = ('ｦｧｨｩｪｫｬｭｮｯｰｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ')  # 0xA6..0xDD


def _kana(b):
    """Octet JP -> caractère demi-largeur (katakana) et drapeau hiragana."""
    if 0xA1 <= b <= 0xDF:
        return chr(0xFF61 + b - 0xA1), False
    if 0x81 <= b <= 0x85:
        return '。「」、・'[b - 0x81], False
    if 0x86 <= b <= 0x9F:
        return chr(0xFF61 + b + 0x20 - 0xA1), True
    if 0xE0 <= b <= 0xFD:
        return chr(0xFF61 + b - 0x20 - 0xA1), True
    return None, False


def _pleine(s):
    import unicodedata
    return unicodedata.normalize('NFKC', s)


def _hira(s):
    return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)


def decode(b, jp=False):
    out = []
    i = 0
    morceau = []     # (texte demi-largeur, hiragana?)

    def vide():
        if morceau:
            # regrouper par type pour que NFKC combine les dakuten
            k = 0
            while k < len(morceau):
                h = morceau[k][1]
                s = ''
                while k < len(morceau) and morceau[k][1] == h:
                    s += morceau[k][0]
                    k += 1
                s = _pleine(s)
                out.append(_hira(s) if h else s)
            morceau.clear()

    while i < len(b):
        c = b[i]
        if c == 0x40 and i + 2 < len(b) + 1:
            vide()
            k = b[i + 1] | b[i + 2] << 8
            i += 3
            if k == 0:
                out.append('|')
            elif k == 5 and b[i:i + 3] == b'@\x04\x00':
                out.append(' // ')
                i += 3
            elif k == 5:
                out.append('{W}')
            elif k == 4:
                out.append('{C}')
            elif k == 1:
                pass
            elif k == 0x898:
                out.append('{P:%02x.%02x}' % (b[i], b[i + 1]))
                i += 2
            elif 0x7D0 <= k <= 0x7D5:
                out.append('{E%d}' % (k - 0x7D0))
            elif k == 6:
                out.append('{HEROS}')
            elif k == 8:
                out.append('{NOM8}')
            elif k == 9:
                out.append('{L}')
            elif k == 10:
                out.append('{/L}')
            else:
                out.append('{@%04x}' % k)
            continue
        if c == 0 and i == len(b) - 1:
            break
        if c == 1:
            vide()
            out.append('…')
        elif jp and c >= 0x80:
            ch, h = _kana(c)
            if ch is None:
                vide()
                out.append('{%02x}' % c)
            else:
                morceau.append((ch, h))
        elif 0x20 <= c < 0x7F:
            vide()
            out.append(chr(c))
        else:
            vide()
            out.append('{%02x}' % c)
        i += 1
    vide()
    s = ''.join(out)
    # '|' juste avant une page : inutile
    s = s.replace('| // ', ' // ')
    if s.endswith(' // '):
        s = s[:-4]
    return s


def lisible(s):
    """Lignes jointes : 'a|b' -> 'a b' (pour la lecture/traduction)."""
    return s.replace('|', ' ').replace('  ', ' ')
