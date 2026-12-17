# Dive Alert — traduction française

**Dive Alert** (Neo Geo Pocket Color, Sacnoth, 1999), entièrement en français, pour les **deux versions**
du jeu (*Matt's Version* et *Becky's Version*) : tous les dialogues de l'histoire (plus de 5 000 boîtes,
avec la personnalité de chacun des 12 Navicoms), les messages de mission, les menus du Dock, le magasin,
l'écran d'équipement, le sonar, la sauvegarde, l'écran titre, la présentation et le prologue.
Un **mode d'emploi en français** est fourni.

<p align="center">
  <img src="screenshots/titre.png" alt="Écran titre" width="240">
  <img src="screenshots/choix_navicom.png" alt="Choix du Navicom" width="240">
  <img src="screenshots/dock.png" alt="Menu du Dock" width="240">
</p>

- **Partie 1 (français)** : jouer en français — le patch et comment l'appliquer.
- **Part 2 (English)** : the translation kit — tools and guide to translate the game into another language.

---

# Partie 1 — Jouer en français

## 1.1 Ce qu'il vous faut

Le patch correspondant à **votre** version du jeu :

| Version | Patch |
|---|---|
| Matt's Version | `patch/DiveAlert_FR_v1.1_Matt.ips` |
| Becky's Version | `patch/DiveAlert_FR_v1.1_Becky.ips` |

et le mode d'emploi : `patch/DiveAlert_FR_Manuel.pdf`.

**Votre propre** copie de la cartouche **américaine/européenne**, non modifiée et sans en-tête. Aucune ROM
n'est fournie ici. Vérifiez-la :

| | Matt's Version | Becky's Version |
|---|---|---|
| Nom (par exemple) | `Dive Alert - Matt's Version (USA, Europe).ngc` | `Dive Alert - Becky's Version (USA, Europe).ngc` |
| Taille | 2 097 152 octets | 2 097 152 octets |
| CRC32 | `EF75081B` | `83DB5772` |
| MD5 | `0c38b2d5d1a2be15d6c15c6b16b7bc98` | `c148b30103de704eeed63dfe7a7d6100` |
| SHA-1 | `0abdf64dd402a8192b0af8127a6ee214173dfe3c` | `64467acf90be6931f9aa532ed8e1fd4dc60946c6` |

Si votre fichier contient déjà une partie sauvegardée (certains émulateurs l'écrivent dans la ROM), ses
empreintes seront différentes : ce n'est pas grave, le patch s'applique quand même. Avec une autre ROM
(japonaise *Burn Hen*, déjà modifiée, autre dump), le patch donnera un jeu cassé.

## 1.2 Méthode A — patch appliqué à la volée par l'émulateur

L'émulateur applique le patch en mémoire à chaque lancement : la ROM d'origine n'est **pas modifiée**.
Posez le fichier `.ips` à côté de la ROM, **sous le même nom**, puis lancez la ROM normalement :

```
Dive Alert - Becky's Version (USA, Europe).ngc
Dive Alert - Becky's Version (USA, Europe).ips
```

Ce patch **agrandit** la ROM (2 Mio → 4 Mio). En cas de souci avec l'application à la volée, utilisez
la méthode B.

## 1.3 Méthode B — créer une ROM française (console, ou tout autre émulateur)

Fabriquez une fois pour toutes une ROM patchée :

- avec un outil IPS courant : **Rom Patcher JS** (dans le navigateur), **Flips** ou **Lunar IPS** ;
  choisissez la ROM, puis le `.ips` de la même version, et enregistrez le résultat ;
- ou avec l'outil fourni (Python 3) :

  ```
  python tools/ips.py apply "Dive Alert - Becky's Version (USA, Europe).ngc" patch/DiveAlert_FR_v1.1_Becky.ips DiveAlert_Becky_FR.ngc
  ```

Depuis la ROM d'origine attendue, la ROM obtenue doit avoir ces empreintes, quel que soit l'outil :

| | Matt's Version (FR) | Becky's Version (FR) |
|---|---|---|
| Taille | 4 194 304 octets | 4 194 304 octets |
| CRC32 | `61D6AFD3` | `2F9C1128` |
| SHA-1 | `fd9e67132c76bfbeeda3704629f80e57dfd6de31` | `9469a0f6bc5238ab79268ac7703cad8403862e6f` |

## 1.4 Ce qui a été vérifié, ce qui ne l'a pas été (v1.1)

**Nouveau en v1.1** :
- correction du fichier de patch : la v1.0 laissait à l'outil de patch le soin de remplir une partie de la
  zone ajoutée (2 Mio → 4 Mio) avec des zéros ; certains outils la remplissent avec des FF, ce qui abîmait
  le jeu (lettre manquante à l'écran titre, glitchs à la saisie du nom, dialogues absents). Le patch écrit
  maintenant tout lui-même ;
- majuscules accentuées redessinées à la hauteur des autres majuscules (ÉQUIPER, ENTRÉE, ÉMERGE…) ;
- « Choisis un sous-marin » ne déborde plus de son cadre ; « Réparé ! » et « Vendu ! » avec l'espace.

Vérifié à l'émulateur, dans les deux versions : présentation et prologue, écran titre, création de partie
(nom, choix et nom du Navicom, choix et nom du SAS), scène d'ouverture, première mission (sonar, combat,
messages de mission, menu de combat, INFO), retour au Dock et les 8 entrées de son menu (magasin, écran
d'équipement, missions, entraînement, combat en réseau, fiche des SAS vus, sauvegarde).

Tout le texte est contrôlé automatiquement (largeur des lignes, place disponible, codes du jeu). Les
répliques trop longues pour la mémoire du jeu sont découpées en plusieurs boîtes : les 76 répliques
concernées (685 pages) ont été rejouées une à une à l'émulateur. Le mécanisme qui déplace le script a été
validé en le faisant tourner sans traduction : jeu identique à l'original.

Pas encore vu à l'écran en situation : la plupart des scènes du milieu et de la fin du jeu (relues en
texte, dans l'ordre), la fin, le combat en réseau par câble. Un retour est bienvenu si un texte déborde
ou se coupe. La ROM n'a pas encore été essayée sur une vraie console.

## 1.5 Choix de traduction

- Traduit depuis le **japonais** (le jeu est en kana), l'anglais servant d'aide : la version américaine
  prend beaucoup de libertés et contient des contresens. On **adapte** plutôt qu'on ne traduit mot à mot :
  chaque réplique doit avoir du sens dite par ce personnage.
- Les **12 Navicoms** gardent leur personnalité : Mo-chu ponctue ses phrases de « miaou », Leita parle un
  sabir à la casse déréglée, Chino est gouailleur, Will vouvoie avec des piques, Chris hésite…
- Noms de la version américaine (ils apparaissent dans les menus et les graphismes) : Sally Suez et son
  vaisseau Lynx, Frank, Bud, Mihara, Arahim, Domus, Terra, CDH, les noms des Navicoms et des SAS.
  **SAS** = « Sous-marin Armé Spécial », les Automen deviennent les **Automates**, les *chips* des
  **jetons**. Les noms de modèles (KRAIT, HELIOS…) restent tels quels.
- Police : minuscules accentuées et quelques capitales ajoutées (é è ê ë à â ù û ô î ï ç œ « » …), aussi
  dans les menus. Les menus gardent leur taille d'origine ; les textes trop longs ont été déplacés.
- Graphismes redessinés en français : écran titre (« COMMENCER / CONTINUER », « VERSION MATT / BECKY »),
  prologue défilant, légendes de la présentation, « Temps » dans l'Entraînement. Laissés tels quels : le
  bandeau « Training! » et « Score » du mini-jeu, les petits titres « DOCK » et « SHOP ».

## 1.6 Mode d'emploi

`patch/DiveAlert_FR_Manuel.pdf` : un mode d'emploi en français (19 pages), avec les mêmes rubriques que
le manuel d'origine, entièrement réécrit et illustré de captures de la version française. Il est fait pour
la version Becky et vaut pour la version Matt (seuls le héros, les Navicoms et les SAS changent).

## 1.7 Crédits

- **Traduction française, police, graphismes, mode d'emploi, outils** : **Tixul**, sous **licence MIT**
  (fichier `LICENSE`) pour les outils et les fichiers de traduction.
- *Dive Alert* © 1999 Sacnoth / SNK. Ce projet de fans n'est ni affilié ni approuvé par les ayants droit.
  Il ne contient **ni ROM, ni BIOS, ni texte d'origine** : le patch ne contient que des octets modifiés,
  et les textes anglais et japonais ne sont obtenus qu'en les extrayant de ses propres ROM.

---

# Part 2 — Translation kit (English)

Everything needed to translate the game into **another Latin-alphabet language**. You edit text files;
the tools rebuild the ROM (the script moved to a second 2 MiB chip, longer lines split into extra boxes,
accented font in dialogues and menus, interface strings rewritten or moved, redrawn title, prologue and
captions) and refuse to build while a rule is broken.

| Folder / file | Content |
|---|---|
| `lang/fr/` | the French translation (text files) and its style guide `CONSIGNES.md` — use it as your template |
| `tools/` | extract the text, check a translation, build the translated ROM and the IPS patch |
| `patch/` | the released French patches and manual |
| `screenshots/` | the screenshots shown at the top of this file |
| `FORMAT.md` | technical notes on the ROM: script engine, text codes, font, menus, images (in French) |

## 2.1 Requirements
- Python 3.9 or later (no other package needed).
- The original **US/European ROM**, Matt's or Becky's Version (hashes in section 1.1): the game is rebuilt
  from it. The build checks it and refuses any other file (a save stored inside the file is ignored).
- The **Japanese ROM** (`Dive Alert - Burn Hen (Japan).ngc`, CRC32 `C213941D`) only to extract the
  Japanese text shown next to the English one.

## 2.2 Steps
1. **Extract the text** from *your own* ROMs (it is not distributed):
   ```
   python tools/extrait.py "Dive Alert - Matt's Version (USA, Europe).ngc" "Dive Alert - Burn Hen (Japan).ngc"
   python tools/lots.py
   python tools/hors.py "Dive Alert - Matt's Version (USA, Europe).ngc"
   ```
   This writes `out/lots/lot_01.tsv` … `lot_25.tsv` (dialogue blocks: `key · speaker · English ·
   Japanese`) and `out/hors_en.tsv` (interface strings: `address · room in bytes · references · English`).
2. **Copy** `lang/fr` to `lang/<code>` (e.g. `lang/es`), rename the files (`lot_NN_fr.tsv` →
   `lot_NN_<code>.tsv`, `hors_fr*.tsv` → `hors_<code>*.tsv`) and translate (rules below).
3. **Check, then build** the ROM and the patch, and test in an emulator:
   ```
   python tools/controle.py --lang <code>
   python tools/build.py --rom "Dive Alert - Matt's Version (USA, Europe).ngc" --lang <code> --ips
   python tools/build.py --rom "Dive Alert - Becky's Version (USA, Europe).ngc" --lang <code> --ips
   ```
   Output: `out/<code>_matt.ngc` / `out/<code>_becky.ngc` and their `.ips` (checked by re-applying them).
   ⚠️ Distribute the **.ips** only, never the ROM.

## 2.3 File formats and rules

`lang/<code>/lot_NN_<code>.tsv` — dialogues, one line per block: `key<TAB>text` (UTF-8). A block with no
line keeps its English; a block whose English text is identical to another one gets the same translation.
- write normal sentences: the tool wraps at **12 columns × 4 lines** by itself; ` // ` starts a **new
  page** (the player presses a button), `|` forces a new line;
- keep the game codes: `{E0}`…`{E5}` (portrait expression), `{L}…{/L}` (slowly displayed dots),
  `{HEROS}` (player's name, counted 8), `{NOM8}`; `…` is one character;
- a block may grow as needed: past 300 bytes it is split automatically into several blocks.

`lang/<code>/hors*.tsv` — interface strings, `address<TAB>text` (address from `out/hors_en.tsv`):
- the text is written as is, `$`/`#` prefix included (`$` is switched to `#` automatically when the text
  has accented letters); `·` explicit space; `|` end of a line of a **12-column** help box (the line is
  padded); `¶` new line in the set-up screen; `~` at the start: wrap automatically at 12 columns;
- the room is the free space after the English string; a longer string is moved to the second chip when
  the game designates it by a pointer the tool can rewrite, otherwise the build stops;
- `hors_fr_gen.tsv` (mission messages, 12 Navicom variants each) is produced by `tools/hors_gen.py`
  from per-Navicom templates.

Characters: `A-Z a-z 0-9`, `. , ; : ! ? - ' " ( ) &`, `…`, `« »` and
`é è ê ë à â ä î ï ô ö ù û ü ç œ É È Ê À Â Ç Ô Î Ù Û`, drawn on unused kana of the font (`ORDRE` in
`tools/police.py`: change them there for your language).

Language-specific graphics live in the tools (edit them for your language): `tools/titre.py` (title
screen menu and subtitle, mini-game « Temps »), `tools/prologue.py` (the six pages of the scrolling
prologue, `TEXTE_FR`), `tools/legendes.py` (captions of the attract sequence).

## 2.4 Credits and legal
- French translation, font, graphics, manual and tools: **Tixul**, released under the **MIT License**
  (see `LICENSE`).
- *Dive Alert* © 1999 Sacnoth / SNK. This fan project is not affiliated with or endorsed by the rights
  holders. It contains **no ROM, no BIOS and no original game text**; the English and Japanese text is
  only obtained by extracting it from your own ROMs.
