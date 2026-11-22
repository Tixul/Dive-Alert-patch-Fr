# Dive Alert — notes techniques (ROM, script, texte, menus, images)

Tout ce qui suit a été mesuré sur la ROM américaine/européenne d'origine (2 Mio). Adresses **fichier**
sauf mention ; la cartouche est vue en CPU 0x200000 (fichier 0 = CPU 0x200000) ; la 2e puce de la ROM
traduite (fichier 0x200000) est vue en CPU 0x800000.
*Matt's Version* et *Becky's Version* ne diffèrent que de 3 octets : l'en-tête et l'octet **0x18C5**
(01 = Matt, 00 = Becky ; copié en RAM 0x4594). Le même travail sert aux deux. La ROM japonaise (*Burn Hen*)
a le même moteur et le même bytecode (quelques sections retouchées), à d'autres adresses.

## Chaîne de construction
`tools/build.py` : ROM d'origine (zone des sauvegardes 0x1E0000-0x1FFFFF remise à FF, CRC vérifié) →
police accentuée (`police.py`) → 27 sections du script recopiées sur la puce 2 avec le texte traduit
→ chaînes d'interface (`hors.py`) → écran titre (`titre.py`) → légendes (`legendes.py`) → prologue
(`prologue.py`) → ROM de **4 Mio** → patch IPS depuis la ROM d'origine, revérifié.

## Script (5 023 blocs de texte)
- Interpréteur 0x201CB3. 27 **sections**, table **0x235216** (5 octets par entrée : id, pointeur u32) ; les
  points d'entrée de chapitre sont aussi écrits en dur par 25 `ld XWA, base` (opcode 0x40) dans
  0x21528A-0x215F93. Le build repointe les deux.
- Compteur 16 bits **relatif à la base** de la section (RAM 0x49A2, base 0x49A6) : une section fait au plus
  64 Kio. var0 = compteur de l'instruction courante ; un appel calcule son retour par `0D r 00 00 00 ;
  0A r 00 n 00` (var r = var0 + n), donc le code ne doit pas bouger.
- Opérandes (`tools/vm.py`) : 0A-0F, 17, 18, 35 : 4 octets · 10 (saut), 11, 12, 13, 14 (sauts
  conditionnels, décalage ABSOLU dans la section) : 2 · 15, 16, 1E, 20, 21, 32, 33, 34 : 2 (21/34 = saut à
  la valeur d'une variable) · 1F : 0 (fin) · **64 off** : affiche le bloc texte base+off · 66, 67, 7F, 81,
  86 : 2 · 87 : 2 (saut vers une autre section) · 65, 68-7B, 7D, 7E, 80, 82-85 : 0.
- `7C xx` ouvre un bloc conditionnel que la machine **balaie octet par octet** jusqu'à 7D/7E en ne sautant
  que les opérandes de 64 et 7F : un décalage écrit dans un tel bloc ne doit pas contenir 64, 7D, 7E, 7F.
- Bloc texte = `[longueur u16][octets]`, copié dans le tampon RAM **0x4838 de 300 octets** (la pile de la
  machine suit). Codes `@` + mot 16 bits : 0000 fin de ligne, 0005+0004 page (attente + effacement),
  0001 début, **0898 + mot** portrait (personnage = octet bas, expression = octet haut), 07D0-07D5
  expression, 0006 nom du héros, 0008 nom (Navicom), 0009 / 000A passage lent ; octet 01 = glyphe « … » ;
  00 final. Boîte : 12 colonnes, 4 lignes par page (3 visibles, défilement).
- Personnages (octet bas du portrait) : 00 Matt, 01 Becky, 02 Sally, 03 mécanicien, 04 programmeur,
  05 Mihara, 06 CDH, 07 voix système, 08-0D Navicoms garçons (Bryce, Chino, Aidan, Chris, Will, Mo-chu),
  0E-13 filles (Crissy, Ezra, Hannah, Sam, Leita, Myala).
- Reconstruction : chaque section est recopiée telle quelle sur la puce 2 ; les blocs anglais traduits sont
  libérés et remplis par les blocs traduits (plus gros d'abord), puis la fin de la fenêtre de 64 Kio.
  Seuls les opérandes des `64` changent. Un texte de plus de 300 octets est coupé en plusieurs blocs :
  `64 off` devient `10 T`, avec en T : `64 o1 ; 64 o2 ; … ; 10 retour` (le jeu enchaîne déjà deux `64`
  239 fois). Sans traduction, le jeu est identique à l'original.
- Alignement anglais/japonais (`tools/extrait.py`) : même suite d'instructions dans les deux ROM
  (comparaison des opcodes, sans les opérandes de texte et de saut).

## Police
Dialogues : 8 × 8, 2 bits/pixel, fichier **0x36162** + 16 × code (ASCII ; les kana 0x80-0xFF sont présents
mais inutilisés en anglais). Accents dessinés en **0xA0-0xBA** (`tools/police.py`).
Menus : ils écrivent le code du caractère **comme numéro de tuile** ; les tuiles 0-255 sont la police
système du BIOS (avec kana en 0xA0+), chargée par la routine 0x217408 (`ld RW3,5 ; ld RA3,3` =
VECT_SYSFONTSET). Le build la détourne vers un crochet (puce 2, 0x800000) qui appelle le BIOS puis recopie
les 27 glyphes accentués en tuile 0xA0 (RAM vidéo 0xAA00).
Rendu des menus (0x2045EE) : `$` = mode hiragana (codes 0xA0-0xBF décalés de −0x20, 0xC0-0xDF de +0x20),
`#` = mode katakana (codes tels quels), 0xDE/0xDF = (han)dakuten superposé : une chaîne accentuée doit
être en mode `#`.

## Chaînes d'interface (0x378CE-0x41C96)
Chaînes C (réserve de littéraux alignée sur 2 octets, ou tableaux `char[11]`, `char[50]`, `char[100]`).
Place disponible = jusqu'au prochain octet non nul. Références réécrites quand une chaîne est déplacée
(`tools/hors.py`) : pointeur u32 en données, `lda r,(adr24)` (`F1/F2 lo mid hi 3r`) et
`pushw haut ; pushw bas` (`0B 23 00 0B lo hi`). Boîtes d'aide : 12 colonnes, retour à la ligne par position
(sans code) ; écran d'équipement 0x4136E-0x41C96 : chaînes avec `0A` (nouvelle ligne).
Messages de mission : groupes de **13 cases de 50 octets** (Bryce, Chino, Aidan, Chris, Will, Mo-chu,
Crissy, Ezra, Hannah, Sam, Leita, Myala, case vide) ; groupe « amélioration » 0x3D400 : 13 cases de 100
octets, message neutre en premier.
Noms des Navicoms, sous-marins, armes, pièces : tableaux à part (codes produits gardés en anglais).

## Images
Tuiles 2 bits/pixel brutes : 8 lignes de u16 petit-boutiste, pixel x = bits (14 − 2x, 15 − 2x).
Cartes : mots `tuile | attributs << 8`, pas de 32 mots par rangée, base de tuile ajoutée par le chargeur
(0x20051E : plan, x, y, largeur, hauteur, pointeur, …, base).
- **Menu titre** (`titre.py`) : tuiles 0x2910BC chargées par 0x2118AE (13 tuiles en 0x19A), carte 0x290FFC
  (3 appels + un pointeur de données en 0x91394), zone 7 × 3 en (7, 14). Le build charge 20 tuiles depuis
  la puce 2 (0x1A7/0x1A8 recopiées) et élargit la zone à 9.
- **Sous-titre** « VERSION MATT/BECKY » : 250 tuiles depuis 0x2904E0 (Matt) ou 0x2AC894 (Becky) selon
  RAM 0x4594 ; cartes plan 0x2901E0 / 0x2AC594 (20 × 6), rangées 4-5. Recomposé avec les lettres d'origine,
  réécrit sur place (23/24 et 28/29 tuiles).
- **Prologue** : 6 pages, table **0x39206** (par page : tuiles u32, carte u32) ; 150 tuiles (0x960
  octets) chargées en 0x100, carte 20 × 12, plan 0 à y = 19, police fine monochrome. Pages refaites sur la
  puce 2 (au plus 150 tuiles chacune).
- **Légendes de la présentation** (sprites chaînés) : sigle SAS (tuiles 382-410, ROM 0x12EE98, grille
  9 × 4, tuile 390 = vide partagée) et « Gardiens » (227-236, ROM 0x131988, tuile 237 vide partagée).
- **Mini-jeu** : « Time » = 4 tuiles en clair en 0xB03E8.
