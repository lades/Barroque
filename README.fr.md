# Barroque

[![Gratuit. Dépensez votre argent ailleurs](https://img.shields.io/badge/gratuit-d%C3%A9pensez%20votre%20argent%20ailleurs-c8102e?style=for-the-badge)](#votre-argent)

**Le musée de l'art modeste.** 89 chefs-d'œuvre sur les 72 × 16 pixels de la BUSY Bar, la plupart
en visite guidée : l'ensemble, puis les détails, comme l'œil parcourt un tableau. Chacun avec son
cartel, sa remarque pince-sans-rire et son petit bip. Entre deux
œuvres, le personnel du musée fait des annonces : les poubelles, la météo, les anniversaires, à
qui le tour de la vaisselle. L'app tourne sur la BUSY Bar elle-même : ni serveur, ni compte.

[English](README.md) · Français

![La Joconde sur 72x16 LED : le visage, les yeux, le sourire, les mains](docs/mona_lisa.gif)

L'avant pour la pièce, l'arrière pour vous : pendant qu'une œuvre est accrochée devant, l'écran
arrière porte son cartel complet.

![Pale Blue Dot : le cartel devant, le cartel complet et la remarque derrière](docs/both-displays.png)

Maintenez **START** pour la visite guidée : un exemple de tout, avec des prénoms inventés, sans
rien régler.

Les écrans parlent **anglais, français, allemand ou espagnol** : un réglage, sans réinstaller.

Fait avec une IA, du premier octet à la dernière blague : [détails](#fait-avec-une-ia).

## La collection

![Toutes les œuvres](docs/gallery.png)

| Salle | Ce qu'on y voit |
| --- | --- |
| 1, 2 | Peinture : Hokusai, Léonard (la Joconde, des yeux jusqu'aux mains), Van Gogh, Vermeer, Monet, Klimt, Bruegel, Mondrian... |
| 3 | Légendes : sculpture, cinéma, photographie (Einstein tire la langue), affiches, Lascaux, la tapisserie de Bayeux |
| 4 | Vues : aurore boréale, geyser, phare dans la tempête, Saturne, baleine à l'heure du déjeuner... |
| 5 | Tour du monde : les rouleaux des animaux joueurs, les Cinq Bœufs, les oies de Meïdoum, le Taj Mahal, les moaï, la Catrina, une mosaïque de Pompéi, le Point bleu pâle... |
| 6 | Salle du soir : coquine, jamais explicite. Fermée sauf si vous l'ouvrez, éventuellement le soir seulement |
| 7 | L'équipe de nuit : les Yeux du diable, Des yeux dans les bois, Extinction des feux. Ouverte du coucher au lever du soleil seulement, une œuvre sur trois est alors la sienne |
| 8 | Nouvelles acquisitions : des œuvres qui arrivent du [site du musée](https://lades.github.io/Barroque/), sans nouvelle version de l'app |

Un tableau entier tassé dans 72 × 16 LED ne garde guère que ses couleurs : la galerie promène
donc une caméra sur une reproduction, en plans que l'app mélange : chacun part de toute la largeur
du tableau et y revient, et entre les deux le parcourt de haut en bas, plonge sur un détail, ou
glisse lentement d'un détail à l'autre. Chaque LED est la moyenne de la photographie qu'elle
recouvre, et les tons sont étirés pour garder le contraste de l'original. Un rouleau ou un panneau plus large que le bandeau est parcouru en travelling ; le
cheval de Muybridge galope de nouveau, photo après photo de sa planche. Le
[studio](studio/README.md) fait tout cela en Python.

![Les étapes de la visite de la Joconde](docs/tour.png)

Les reproductions sont libres de toute condition : domaine public, CC0 ou don (photographies de
tableaux, images de la NASA et du National Park Service, photographes qui ont donné les leurs) : la
liste, avec auteurs et liens, est dans [studio/sources/CREDITS.md](studio/sources/CREDITS.md).
Quelques œuvres sans photographie libre, et les scènes de notre cru, sont dessinées LED par LED. La
galerie se joue aussi en **quiz** : l'œuvre d'abord, la réponse ensuite.

### Salle 8 : nouvelles acquisitions

Une photo et une petite fiche déposées dans [acquisitions/](acquisitions/README.fr.md) deviennent
une visite guidée, le lendemain matin, sur toutes les BUSY Bar dont la salle 8 est ouverte. GitHub
fabrique la visite et la publie sur un [site statique](https://lades.github.io/Barroque/) ; la
barre lit la liste au démarrage de l'app, puis une fois par nuit, télécharge par petits morceaux ce
qui lui manque et décroche ce qui n'est plus sur la liste. La salle montre 24 œuvres au plus, les
plus récentes. Il faut le firmware 1.4.1 ; avec un plus ancien, la salle reste vide.

La BUSY Bar ne joue que les animations du paquet installé : l'app dessine donc ces œuvres
elle-même, huit images par seconde, chacune faite de quatre carreaux de 32 couleurs. Le site ne
fournit que des images et des mots, jamais de code.

### La règle des tiers sur un bandeau

L'écran est quatre fois et demie plus large que haut. Chaque œuvre dessinée déclare où l'œil doit
se poser, et un outil mesure où il se pose vraiment (les visites comptent comme des travellings) :

![Des œuvres avec la grille des tiers](docs/thirds.png)

```
$ python -m barroque_studio lint
89 works: 8 on a third, 2 centred on purpose, 0 without a single subject, 79 panning, 0 to fix
```

## Les annonces

- **Rappels** (8) : poubelles, recyclage (une semaine sur deux au besoin), vaisselle, linge,
  coucher, devoirs, plantes, gamelle, mettre la table, ou votre propre texte, chacun avec son
  icône, son jingle et plusieurs façons de le dire. Un rappel peut insister jusqu'à une heure
  donnée. **OK** veut dire *c'est fait*.
- **Un volontaire et une série** : avec les prénoms du foyer, les corvées désignent celui dont
  c'est le tour ; les séries se comptent et valent parfois un trophée.
- **Météo sans rien remplir** : la barre est située par le service météo de BUSY, Open-Meteo donne
  le détail. Frise des 24 heures, pluie, vent, gel, lever du soleil, tenue du jour. L'heure, les
  dates et les unités suivent le lieu.
- **Anniversaires et dates** (8) : une semaine avant, la veille, le jour même avec feu d'artifice.
- **La phrase du jour** : vendredi 13, pleine lune, lundis.
- **START** fait le tour : météo, anecdote, blague, dates, liste de tâches, tirage au sort, à venir.
- **Heures calmes** : horloge tamisée et phase de la Lune.

## Les boutons

| Bouton | Effet |
| --- | --- |
| Molette | Parcourt : œuvre suivante ou précédente ; dans un message, ses écrans. Ou le volume, au choix |
| OK | Pendant un rappel : *C'est fait !* Sinon : suivant |
| START | Météo, anecdote, blague, dates, liste, tirage au sort, à venir |
| START maintenu | La visite guidée |
| OK maintenu | *À venir* : prochains rappels et rendez-vous, état de la météo et de Home Assistant |
| Retour | Passe le message en cours. Sur la galerie, deux fois : quitte |

## Ce qu'elle change sur la barre

- **Le témoin lumineux** (Général > *Témoin lumineux des messages*, activé par défaut) s'allume une
  fois, de la couleur du message : quand un rappel programmé arrive ou insiste (sauf météo,
  anecdote et blague), pour un anniversaire ou une date le jour même, quand un message de capteur
  Home Assistant s'affiche (sauf *Quelqu'un est en déplacement* et les capteurs affichés *En
  continu tant que c'est vrai*), quand le tableau de messages reçoit du nouveau, et pendant la
  visite guidée. Jamais pendant les heures calmes.
- **La luminosité**, seulement si vous le demandez (Heures calmes > *Luminosité la nuit*, désactivé
  par défaut) : la valeur de nuit pendant les heures calmes, *Luminosité le jour* (automatique par
  défaut) le reste du temps. Réglée au démarrage, au début et à la fin des heures calmes, et quand
  ces réglages changent ; la dernière valeur reste après avoir quitté l'app.
- **Le volume**, si la molette *Règle le volume* : il reste tel quel après avoir quitté l'app.

## Home Assistant (facultatif)

Adresse et jeton longue durée dans les réglages de l'app, puis au choix : trois capteurs (fenêtre
ouverte avec le chauffage, visio en cours...), un tableau de messages (`input_text`), le calendrier
familial, la liste de courses, et l'événement `barroque_done` envoyé quand une corvée est faite.
Le détail, avec un exemple d'automatisation, est dans le [README anglais](README.md#home-assistant-optional).

## Confidentialité

Rien ne quitte la barre, sauf la demande de météo (au service météo de BUSY, qui situe la barre par
son adresse internet, puis à Open-Meteo avec des coordonnées arrondies) et, si vous le configurez,
les requêtes vers votre propre Home Assistant.

La salle 8 fait lire à la barre `lades.github.io`, au démarrage de l'app puis une fois par nuit.
C'est un site statique hébergé par GitHub, qui voit l'adresse internet de la barre comme tout site
([déclaration de confidentialité de GitHub](https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement)).
Rien d'autre n'est envoyé : ni identifiant, ni réglage. *Gallery, Room 8* éteint, la barre ne
demande plus rien.

Sur la barre : les *c'est fait* du jour, les séries, si l'accueil a été montré, et les œuvres de la
salle 8.

## Installer, construire, tester

Depuis le catalogue d'apps de la BUSY Bar, ou avec le paquet d'une [release](../../releases) :

```sh
npx -p @busy-app/cli busy-cli app install com.canett.barroque.tgz --addr <ip> --password <mot de passe>
npm install && npm test          # pour construire et tester soi-même (Node.js 22.6 ou plus)
```

La langue des écrans se choisit dans les réglages (*General, Language*). L'écran de réglages
lui-même est en anglais, la BUSY Bar l'affichant tel que le paquet l'a écrit ;
`node tools/build.mjs --settings fr` construit un paquet aux réglages en français.

Testé dans l'[émulateur BUSY Bar](https://github.com/busy-app/busybar-emulator), firmware 1.5.1 :
environ 320 Kio de mémoire sur les 512 auxquels une app a droit, quatre langues comprises ; 410 au
plus, quand une œuvre de la salle 8 passe pendant qu'une autre arrive.

## Fait avec une IA

Barroque a été « vibecodé », et le dit. L'auteur a décrit ce qu'il voulait ; Claude, l'IA
d'Anthropic, a écrit tout le code, le studio qui fait des visites guidées à partir de reproductions
libres des œuvres (et choisi où chaque visite s'arrête), dessiné le reste, composé les jingles et
écrit les textes en quatre langues. La part de l'auteur : l'idée,
les choix, le nom, le ton, et un grand nombre de « non, plus drôle ».

Lisez le code en conséquence : il a été généré, puis vérifié par des machines (96 contrôles sur
une semaine simulée dans chaque langue, l'émulateur officiel de la BUSY Bar, un contrôle de
composition), et non écrit ligne à ligne par un humain. Les signalements de bugs sont les
bienvenus, surtout venant d'humains. La demande de publication au catalogue déclare l'app
entièrement générée par IA.

## Votre argent

Gardez-le. Barroque est gratuit, le restera, et ne propose aucun moyen de payer son auteur : il a
déjà une BUSY Bar, et 89 chefs-d'œuvre à mettre dessus. Même le bouton « Sponsor » en haut de
cette page mène ailleurs.

Si vous tenez vraiment à le dépenser, ces trois-là en feront meilleur usage que la boutique d'un
musée :

- le [Comité international de la Croix-Rouge](https://www.icrc.org/fr/don), pour les populations prises dans les guerres ;
- [Médecins Sans Frontières](https://www.msf.org/donate), pour soigner là où c'est le plus nécessaire ;
- les [Restos du Cœur](https://www.restosducoeur.org), fondés en 1985 par un humoriste, Coluche : la bonne adresse
  pour l'argent qu'une app à blagues vous a donné envie de dépenser.

Aucun n'a de lien avec ce projet, et pas un centime ne passe par lui.

## Licence

Code, dessins, sons et textes : [MIT](LICENSE). Les visites guidées sont faites de reproductions
du domaine public, sous CC0 ou données pour tout usage, listées avec leurs auteurs dans
[studio/sources/CREDITS.md](studio/sources/CREDITS.md). Données météo :
[Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Projet indépendant, sans lien avec le fabricant de la BUSY Bar.
