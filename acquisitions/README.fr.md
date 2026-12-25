# Salle 8 : nouvelles acquisitions

[English](README.md)

Chaque œuvre tient en deux fichiers du même nom : une photo et une fiche. Déposez-les ici, et toutes
les BUSY Bar dont la salle 8 est ouverte la montrent le lendemain matin, sans nouvelle version de
l'app.

## Ajouter une œuvre, depuis un navigateur ou un téléphone

1. **Choisissez une image que vous pouvez utiliser** : domaine public, CC0, la vôtre, ou avec
   l'accord écrit de l'auteur. Tout ce qui est ici est public.
2. **Donnez-lui un nom** en minuscules, chiffres et `_` seulement : `hibou.jpg`. Environ 1200 pixels
   de large, c'est idéal. Une photo à vous ne doit pas contenir le lieu où elle a été prise (les
   téléphones proposent de le retirer au moment du partage).
3. **Écrivez la fiche**, `hibou.json` :

   ```json
   {
     "date": "2026-12-26",
     "kind": "painting",
     "licence": "public-domain",
     "credit": "Nom de l'artiste, année. Musée, ville",
     "source": "https://commons.wikimedia.org/wiki/File:...",
     "words": {
       "en": { "title": "The Night Owl", "by": "Name of the artist, year", "jokes": ["A deadpan remark."] },
       "fr": { "title": "Le Hibou", "by": "Nom de l'artiste, année", "jokes": ["Une remarque pince-sans-rire."] }
     }
   }
   ```

4. **Ajoutez les deux fichiers** sur GitHub : ouvrez ce dossier, *Add file*, *Upload files*, *Commit
   changes*.

L'onglet *Actions* montre la tâche *Room 8*. Verte : l'œuvre est sur le
[site](https://lades.github.io/Barroque/) en deux ou trois minutes, et sur les barres après leur
prochaine visite (au démarrage de l'app, ou la nuit entre 2 h et 5 h). Rouge : ouvrez-la, les
dernières lignes disent en clair (en anglais) ce qui ne va pas dans la fiche. Rien n'est publié tant
que toutes les fiches ne sont pas justes, et les barres gardent ce qu'elles ont.

## La fiche

| | |
| --- | --- |
| `date` | L'arrivée de l'œuvre. Les 24 plus récentes sont accrochées, les autres attendent en réserve |
| `kind` | `painting` (peinture), `print` (estampe), `drawing`, `photo`, `poster`, `sculpture`, `monument`, `nature`, `cosmos`, `cinema`, `machine`, `mosaic`, `embroidery`, `prehistory` ou `tribute` (hommage) |
| `licence` | `public-domain`, `cc0`, `own` (votre photo) ou `permission` (dites de qui dans `credit`) |
| `credit` | Affiché sur le site |
| `source` | La page qui donne la licence. Obligatoire pour `public-domain` et `cc0` |
| `words` | `en` est obligatoire ; `fr`, `de` et `es` si vous pouvez, l'anglais sinon. Jusqu'à 4 `jokes` |
| `points` | Facultatif : ce que la caméra va voir, jusqu'à 6 `[x, y, largeur]`, en fractions de l'image. `[0.5, 0.25, 0.3]` : au milieu, au quart de la hauteur, une fenêtre large de trois dixièmes. Sans cela, la caméra regarde le haut du milieu et les deux côtés |
| `start` | Facultatif : la hauteur de la vue de départ, de 0 (haut) à 1 |
| `sat`, `gamma` | Tons facultatifs : `"sat": 0` pour le noir et blanc, `"gamma": 1.3` pour assombrir |

## Corriger, décrocher

Modifiez un fichier : les barres reprennent l'œuvre. Supprimez les deux : elles la décrochent à leur
prochaine visite ; faites-le tout de suite si quelqu'un réclame ses droits. Un fichier supprimé reste
dans l'historique du dépôt.
