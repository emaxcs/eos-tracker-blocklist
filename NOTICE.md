# Licences, provenance et limites de redistribution

## Code de ce dépôt

Le convertisseur Python, ses tests et le workflow sont placés sous **GPL-3.0-only** (voir [LICENSE](LICENSE)). Il s'agit d'une implémentation indépendante, non affiliée à /e/OS, Murena, Ghostery ou Exodus Privacy. La licence du code n'est pas une nouvelle licence sur les données tierces.

## Base et dépendances amont

La source de conversion est le JSON publié par e Foundation :
- [Dépôt tracker-list](https://gitlab.e.foundation/e/os/tracker-list), [LICENSE GPL v3](https://gitlab.e.foundation/e/os/tracker-list/-/blob/main/LICENSE).
- [Générateur amont](https://gitlab.e.foundation/e/os/tracker-list/-/blob/main/build_list.js), [Exodus](https://gitlab.e.foundation/e/os/tracker-list/-/blob/main/src/exodus_trackers.js), [WhoTracksMe](https://gitlab.e.foundation/e/os/tracker-list/-/blob/main/src/whotracksme_trackers.js) et [StevenBlack](https://gitlab.e.foundation/e/os/tracker-list/-/blob/main/src/hostsfiles_hostnames.js).

| Origine | Conditions annoncées par la source |
| --- | --- |
| [Exodus Privacy](https://github.com/Exodus-Privacy/exodus/blob/v1/doc/api.md) | Résultats API ODbL 1.0 et droits sur les contenus individuels DBCL 1.0 : [ODbL](https://opendatacommons.org/licenses/odbl/1-0/), [DBCL](https://opendatacommons.org/licenses/dbcl/1-0/) |
| [WhoTracks.Me](https://github.com/whotracksme/whotracks.me) | Le projet annonce CC BY 4.0 pour son contenu et MIT pour son code, mais le [fichier SQL exact utilisé par /e/OS](https://github.com/whotracksme/whotracks.me/blob/master/whotracksme/data/assets/trackerdb.sql) porte une exception expresse : CC BY-NC-SA 4.0, Copyright 2017 Ghostery GmbH. |
| [Ghostery TrackerDB](https://github.com/ghostery/trackerdb/blob/main/LICENSE) | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) ; le fichier SQL est un instantané de cette base. |
| [StevenBlack/hosts](https://github.com/StevenBlack/hosts) | [MIT pour le projet](https://github.com/StevenBlack/hosts/blob/master/license.txt), mais les listes agrégées ont leurs propres conditions. Voir le [tableau des sources et licences](https://github.com/StevenBlack/hosts#sources-of-hosts-data-unified-in-this-variant). |
| AdAway (via StevenBlack) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), [source](https://adaway.org/). |

StevenBlack inclut aussi des sources sous CC BY-SA 4.0, CC BY-NC-SA 4.0, MIT, CC0, et des conditions non commerciales spécifiques. Toutes les attributions et licences d'origine restent applicables à leurs contributions respectives.

## Pourquoi la publication est désactivée

Le JSON fusionné n'identifie pas de manière exhaustive la provenance et la licence de chaque nom d'hôte. La licence GPL v3 du dépôt amont ne prouve pas à elle seule une autorisation de republier les contributions tierces sous GPL v3. Les obligations de partage à l'identique et les restrictions non commerciales appellent une clarification auprès des titulaires des droits avant redistribution de la base dérivée entière. Ceci n'est pas une conclusion juridique définitive.

Par prudence, aucun export réel n'est commité, aucun artefact contenant les données n'est publié et le workflow ne fait qu'une validation quotidienne. L'export est disponible localement pour l'usage personnel non commercial, sous réserve des conditions des sources. Ne pas redistribuer sans vérifier les droits et conserver les notices appropriées. Le script ne prétend pas résoudre les questions de licences par une simple conversion de format.

Lors d'une conversion : normalisation des noms d'hôtes, suppression des doublons, exclusion des motifs, des URL partielles et des entrées non conformes. Les groupes de traqueurs, les noms et leurs liens ne sont pas repris dans l'export.
