# Dive Alert (Neo Geo Pocket Color, Sacnoth 1999) — consigne de traduction FR

## Le jeu
Cent ans après l'explosion de Sirius B, la Terre est noyée ; les humains survivants vivent dans des
cités flottantes, les **Domus** (JP キブツ). Le héros (Matt ou Becky, adolescent·e) pilote un
sous-marin **SAS** (JP ASS) avec une IA copilote, le **Navicom** (JP ナビコン), qui s'affiche en portrait
et papote sans arrêt. Ils chassent les **Automates** (JP オートマトン, EN « Automen ») pour gagner des
points et devenir citoyens de **Terra** (JP ランド), la terre promise. L'ordinateur central qui gère
tout, **CDH** (Cur Deus Homo, l'« Ordinateur-Mère », EN Mother Computer), affronte la **Résistance**
menée par **Arahim**. Des pirates (Sally Suez et ses deux acolytes, à la Team Rocket) traînent aussi.

Version Matt : Matt + une Navicom fille (Crissy, Ezra, Hannah, Sam, Leita, Myala).
Version Becky : Becky + un Navicom garçon (Bryce, Chino, Aidan, Chris, Will, Mo-chu).
Le script contient donc presque chaque réplique en 12 variantes (une par Navicom) et 2 variantes du héros.

## Source
- **Le JAPONAIS est l'original** : il fait foi pour le sens, le ton et les personnalités.
- L'anglais (localisation US d'époque) est une aide : il est souvent libre, parfois faux ou
  hors sujet. Ne pas le calquer.
- Noms propres : ceux de la version anglaise (ils apparaissent dans les menus) : Sally Suez,
  vaisseau Lynx, Mihara, Arahim, Domus, Terra, SAS, CDH, Automates. Garde « Mère » / « Ordinateur-Mère »
  pour マスターコンピュータ / Mother Computer.
- Monnaie : « chips » (JP チップ) -> « jetons ». ノルマ -> « quota ». N/Sミッション -> « Mission N » / « Mission S ».
  市民 (しみん) de ランド -> « citoyen de Terra ». Sous-marin = « sous-marin » ou « SAS ».

## Adapter, pas traduire
Chaque boîte doit se comprendre seule et sonner comme un Français qui parle, dans la bouche de CE
personnage. Reformule librement, garde le sens et l'intention de la réplique. Pas de calques, pas
d'ordre des mots bizarre, pas de « télégraphique » sauf si le personnage parle comme ça.
Tutoiement entre le héros et son Navicom. CDH vouvoie le héros. Will vouvoie (poli, pédant).

## Personnalités (d'après le japonais)
- Matt / Becky : ados ordinaires, un peu blasés au début, sincères.
- Crissy : fille enjouée, familière, gentille. Ezra : féminine, assurée, un peu grande sœur (わ/よ).
- Hannah : douce, posée, féminine. Sam : garçon manqué, directe, cash.
- Leita : parle un sabir plein d'anglais (« you », « no problem », « what ? ») et de tics étrangers
  (JP pseudo-chinois « アル », « ヨロシ ») ; l'anglais rend ça par une CaSsE déRégLéE. En français :
  garde la casse déréglée ET glisse des mots anglais/italiens (« Mamma mia », « no problemo », « you »).
- Myala : fillette, phrases d'enfant, naïve, « pourquoi ? ».
- Bryce : garçon décontracté, familier, un peu ado (« trop », « genre »). Chino : gouailleur,
  parler populaire du Sud (JP dialecte du Kansai) — familier, chantant, sans caricature lourde.
- Aidan : garçon calme, posé, rassurant. Chris : timide, hésitant, bégaie un peu (« euh… »).
- Will : poli, pédant, vouvoie, piques condescendantes (« franchement… »).
- Mo-chu : petit robot-chat ; finit ses phrases par « miaou » / « nya », grogne « Mrrr ? » (JP ニャ, うにゅ).
- Sally Suez : cheffe pirate théâtrale, autoritaire, insulte ses deux crétins d'acolytes.
  Mécanicien (JP Kansai) : gouailleur. Programmeur (JP maniéré « ヨ/ワ ») : précieux, maniéré.
  Elle surnomme les Automates « マトンちゃん » (EN « Automorons ») : trouve un jeu de mots (« Automabouls »).
- Mihara : vieil homme du Kansai, bonhomme, un peu geignard (« mon brave »). Il veut qu'on l'appelle
  « Monsieur Mihara », pas « Jun ».
- CDH : solennelle, bienveillante, vouvoiement. Voix système / opérateurs (JP en katakana) : ton
  robotique, phrases courtes (« Licence pilote… Confirmée ! »).

## Format (IMPORTANT)
Fichier d'entrée (`out/lots/lot_NN.tsv`, fabriqué par `tools/extrait.py` puis `tools/lots.py`) : `cle <TAB> perso <TAB> EN <TAB> JP`. « (suite) » = même locuteur, bloc suivant.
Tu écris `lang/fr/lot_NN_fr.tsv` : une ligne par clé, `cle <TAB> texte français`, toutes les clés,
dans l'ordre, rien d'autre (pas d'en-tête).
- `//` = nouvelle page (le joueur appuie sur un bouton). Garde à peu près le découpage en pages du
  japonais. Une page = 4 lignes de 12 caractères : vise **≤ 44 caractères par page** ; au-delà,
  coupe en deux pages. Je fais le retour à la ligne automatiquement (n'en mets pas).
- Codes à recopier tels quels, à l'endroit logique : `{E0}`…`{E5}` (changement d'expression du
  portrait, en début de page en général), `{L}…{/L}` (points de suspension affichés lentement : garde
  `{L}…{/L}` là où le japonais a ses « … »), `{HEROS}` (nom du héros, 8 lettres max), `{NOM8}`.
  `…` est UN caractère (points de suspension). Ne crée pas d'autres codes.
- Caractères autorisés : lettres, chiffres, espace, `. , ; : ! ? ' " - ( ) & … « »` et les accents
  é è ê ë à â î ï ô ù û ç œ É È Ê À Ç Ô. Pas de tiret long ni d'apostrophe courbe.
- Ponctuation française : espace avant `? ! :` (je l'empêche de passer seule à la ligne).
- Mots courts de préférence (12 colonnes !) : un mot de plus de 12 lettres est coupé brutalement.
- Une ligne entièrement vide n'existe pas. Si le japonais est vide, traduis l'anglais.

## Choix fixés après l'essai (lots 01-02) — à respecter
- マスターコンピュータ / Mother Computer -> « la Mère » (« Ordinateur-Mère » dépasse 12 colonnes).
- いじゅう(シカク) -> « le droit de partir vivre sur Terra » ; サクテキ -> « repérage » ;
  かんない -> « (rentrer) à bord » ; エマージェンシーコール -> « appel d'urgence » ; きんきゅうシンゴウ -> « signal de détresse ».
- Radar (pas sonar). Quand le héros peut être Matt OU Becky (lignes dites AU héros par CDH, Mihara,
  etc.), évite les accords masculin/féminin ; pour une réplique de Matt : masculin, de Becky : féminin.
- `{NOM8}` : nom du Navicom (il peut parler de lui/elle-même à la 3e personne).
- Un `{L}…{/L}` collé à un mot compte dans la largeur : mets une espace avant s'il suit un mot long.
