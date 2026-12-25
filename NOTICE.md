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

## Redistribution de l'export

L'export HOSTS est fourni à titre non commercial, en s'appuyant sur la publication GPL v3 de la base /e/OS par e Foundation. Le fichier LICENSE amont est conservé intégralement. Cet export ne prétend pas attribuer une licence uniforme à des contributions tierces dont les droits diffèrent : les conditions originales, obligations d'attribution et de partage à l'identique demeurent applicables à leurs contributions respectives. En particulier, les contributions Ghostery restent sous CC BY-NC-SA 4.0 et les droits sur les données Exodus sous ODbL 1.0 / DBCL 1.0. Les copies des notices [Ghostery](licenses/Ghostery-CC-BY-NC-SA-4.0-NOTICE.txt) et [StevenBlack](licenses/StevenBlack-MIT.txt) sont conservées.

Le fichier généré cite sa révision amont immuable, l'empreinte du JSON et le code de conversion. Il ne contient pas les noms, descriptions, catégories ou liens propres aux traqueurs, mais uniquement les noms d'hôtes extraits et les métadonnées de provenance.

Le JSON fusionné n'identifie pas la licence de chaque nom d'hôte. La compatibilité de toutes les obligations de partage à l'identique et des restrictions non commerciales n'a pas été confirmée par les titulaires de droits : la licence GPL du dépôt amont ne prétend pas effacer ces conditions. Cette notice ne constitue pas un avis juridique ni une garantie de droits ; toute réutilisation, notamment commerciale, doit vérifier les licences applicables. Les auteurs de ce projet ne revendiquent aucun droit exclusif sur les données tierces.

## Sources indirectes de StevenBlack

La liste StevenBlack sert à enrichir les noms d'hôtes sélectionnés, elle n'est pas importée intégralement. La provenance exacte par domaine n'est pas fournie. Les sources indiquées dans le [tableau amont](https://github.com/StevenBlack/hosts#sources-of-hosts-data-unified-in-this-variant) comprennent :
- Steven Black (MIT), AdAway (CC BY 3.0).
- FadeMind hosts.extras (MIT : add.2o7Net, add.Dead, add.Risk, add.Spam, UncheckyAds).
- Mitchell Krog / Badd-Boyz-Hosts (MIT), bigdargon / hostsVN (MIT).
- FiltersHeroes / KADhosts (CC BY-SA 4.0), jamiemansfield / minecraft-hosts (CC0 1.0).
- MVPS HOSTS (CC BY-NC-SA 4.0), Dan Pollock / someonewhocares (usage non commercial avec attribution).
- Tiuxo (CC BY 4.0), Peter Lowe / yoyo.org (conditions à vérifier : le tableau amont ne précise pas de licence).

Leurs licences et attributions restent à consulter dans les dépôts source lorsque leurs contributions sont utilisées.

Lors d'une conversion : normalisation des noms d'hôtes, suppression des doublons, exclusion des motifs, des URL partielles et des entrées non conformes. Les groupes de traqueurs, les noms et leurs liens ne sont pas repris dans l'export.
