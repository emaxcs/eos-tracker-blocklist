# Liste de traqueurs /e/OS - VPN locaux et filtres DNS

Convertisseur indépendant de la base de traqueurs d'Advanced Privacy (/e/OS) vers le format HOSTS, utilisable avec TrackerControl ou tout filtre DNS compatible. Avec un filtre VPN local compatible, aucun serveur DNS externe dédié n'est requis pour appliquer la liste sur le téléphone.

> **Export public non officiel et à but non commercial.** La base est convertie à partir du dépôt public /e/OS, sous GPL v3 ; les conditions des contributions tierces demeurent applicables. Voir [NOTICE.md](NOTICE.md).

## État de la liste publiée

[![État de la pipeline](https://github.com/emaxcs/eos-tracker-blocklist/actions/workflows/update.yml/badge.svg?branch=main)](https://github.com/emaxcs/eos-tracker-blocklist/actions/workflows/update.yml)

Cet encart est généré automatiquement à partir des statistiques de la dernière liste publiée, sans intervention manuelle.

<!-- BEGIN GENERATED TRANSPARENCY -->

Date de génération de la source : **03/12/2026 à 16:03 UTC**

Révision GitLab : [221a0c7fde40](https://gitlab.e.foundation/e/os/tracker-list/-/raw/221a0c7fde40c6f24985afaeaaa02077c7124b2e/list/e_trackers.json)

| Indicateur | Valeur |
| --- | ---: |
| Traqueurs référencés | 1 396 |
| Occurrences totales de noms d'hôtes | 12 800 |
| Occurrences répétées | 611 |
| Entrées uniques amont | 12 189 |
| Entrées uniques acceptées | 12 157 |
| Entrées normalisées | 0 |
| Collisions de normalisation | 0 |
| Domaines uniques exportés | 12 157 |
| Entrées uniques exclues | 32 |
| Occurrences d'entrées exclues | 40 |
| Taux de reprise des entrées uniques | 99,7375 % |
| Domaines exportés / entrées uniques | 99,7375 % |

### Répartition des exclusions

| Motif | Entrées uniques |
| --- | ---: |
| point initial : motif de suffixe possible, non représentable en HOSTS | 22 |
| motif générique incompatible avec HOSTS | 7 |
| nom d'hôte non conforme | 2 |
| URL, chemin ou fragment incompatible avec HOSTS | 1 |

Détail exhaustif : [rejected.txt](rejected.txt). Statistiques et empreintes : [stats.json](stats.json).

<!-- END GENERATED TRANSPARENCY -->

**Limites :** la couverture mesure les entrées reprises de la base, et non l'efficacité réelle du blocage. Les motifs incompatibles avec HOSTS sont exclus, pas interprétés arbitrairement. Voir [les écarts et leur justification](#transparence--couverture-et-écarts-avec-eos).

La pipeline vérifie quotidiennement la source et son schéma. Si elle échoue, la dernière liste valide et cet encart restent inchangés. La date ci-dessus est celle de la génération amont, pas celle de la dernière vérification. Pour connaître le résultat de la dernière tentative, consulter [les exécutions GitHub Actions](https://github.com/emaxcs/eos-tracker-blocklist/actions/workflows/update.yml).

## Fonctionnement

1. Identification de la dernière révision de la [base officielle](https://gitlab.e.foundation/e/os/tracker-list/-/raw/main/list/e_trackers.json), puis téléchargement HTTPS de la source correspondant à cette révision.
2. Contrôle de l'empreinte du fichier LICENSE amont, vérification du JSON et extraction des champs `hostnames`.
3. Normalisation DNS et déduplication.
4. Exclusion des motifs, fragments d'URL et noms non conformes.
5. Export HOSTS avec correspondance exacte ; préservation de l'ancienne liste en cas d'échec.

Aucune dépendance Python externe. Le contrôle utilise une taille minimale de 1 000 domaines et refuse une réduction supérieure à 30 % par rapport à un export existant.

## Générer pour un usage local

Python 3.10+ :

```bash
git clone https://github.com/emaxcs/eos-tracker-blocklist.git
cd eos-tracker-blocklist
python3 update.py --output hosts.txt
```

Exemple synthétique de format :

```text
0.0.0.0 example.com
0.0.0.0 sub.example.com
```

## Compatibilité et installation

**URL HTTPS de la liste de blocage :**

```text
https://raw.githubusercontent.com/emaxcs/eos-tracker-blocklist/main/hosts.txt
```

Utiliser cette URL dans les applications acceptant une source HOSTS personnalisée. Ne pas utiliser l'adresse de la page GitHub ni celle du JSON amont. Le fichier [hosts.txt](hosts.txt) contient la révision source, l'empreinte SHA-256 du JSON, son horodatage et les notices de provenance.

| Application | Import direct par URL | Filtrage | Actualisation côté client |
| --- | --- | --- | --- |
| [TrackerControl](https://github.com/TrackerControl/tracker-control-android) | Oui, version complète, mode Standard ou Strict | VPN local Android | Selon les options de mise à jour des listes |
| [AdAway](https://adaway.org/) | Oui | VPN local Android sans root | Selon les paramètres de mise à jour |
| [NetGuard](https://github.com/M66B/NetGuard) | Oui, version GitHub | VPN local Android | Téléchargement manuel dans les paramètres |
| [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) | Oui | Serveur DNS | Automatique selon l'intervalle configuré |
| [Pi-hole](https://pi-hole.net/) | Oui | Serveur DNS | Actualisation de Gravity |
| [RethinkDNS](https://github.com/celzero/rethink-app) | Non, import d'une URL arbitraire non pris en charge à ce jour | VPN local avec DNS filtrant externe pour cette liste | Assurée par le serveur DNS |

Compatibilité établie à partir des documentations et du code des projets, vérifiés le 25 décembre 2026 ; les imports sur chaque application n'ont pas fait l'objet de tests fonctionnels. Les intitulés des menus peuvent varier selon les versions et la langue.

### TrackerControl

1. Installer la version complète depuis [F-Droid](https://f-droid.org/packages/net.kollnig.missioncontrol.fdroid/) ou les [versions GitHub](https://github.com/TrackerControl/tracker-control-android/releases).
2. Dans les paramètres, sélectionner le mode Standard (recommandé) ou Strict.
3. Dans les paramètres avancés de blocage, repérer l'option d'ajout d'une URL de liste de blocage, distincte de l'import d'un fichier HOSTS local.
4. Coller l'URL HTTPS de `hosts.txt`, puis actualiser les listes et activer leur mise à jour automatique si proposée.
5. Activer le VPN local de TrackerControl.

La version Play Store (Slim) et le mode Minimal ne permettent pas cette utilisation complète. La liste s'ajoute aux sources internes, elle ne les remplace pas.

Références : [projet officiel et modes de blocage](https://github.com/TrackerControl/tracker-control-android), [format des listes personnalisées](https://github.com/TrackerControl/tracker-control-android/discussions/387).

### AdAway

1. Installer [AdAway depuis F-Droid](https://f-droid.org/packages/org.adaway/).
2. Choisir le mode VPN local (sans root).
3. Dans les sources de fichiers HOSTS, ajouter une source avec le bouton d'ajout.
4. Coller l'URL de `hosts.txt`, enregistrer, puis télécharger/appliquer les listes.
5. Activer le blocage et configurer les mises à jour des sources.

Références : [site officiel](https://adaway.org/), [paramètres des sources HOSTS dans le code](https://github.com/AdAway/AdAway/blob/master/app/src/main/res/values/strings_hosts.xml).

### NetGuard

1. Installer la [version GitHub](https://github.com/M66B/NetGuard/releases), la version Play Store ne proposant pas le blocage HOSTS.
2. Dans les options avancées, activer le filtrage du trafic, le blocage des domaines et la gestion des applications système.
3. Dans les paramètres de sauvegarde, renseigner l'URL du fichier HOSTS.
4. Lancer le téléchargement du fichier HOSTS puis activer NetGuard.
5. Relancer le téléchargement pour récupérer les prochaines mises à jour.

Attention : le téléchargement remplace le fichier HOSTS existant de NetGuard. L'import avec ajout depuis un fichier local est une autre possibilité.

Référence : [documentation officielle du blocage HOSTS](https://github.com/M66B/NetGuard/blob/master/ADBLOCKING.md).

### AdGuard Home

1. Dans l'interface d'administration, ouvrir **Filtres → Listes de blocage DNS**.
2. Ajouter une liste personnalisée nommée `/e/OS Advanced Privacy (non officielle)`.
3. Coller l'URL de `hosts.txt`, enregistrer et actualiser les filtres.
4. Configurer l'intervalle de vérification des mises à jour des filtres.
5. Configurer le téléphone pour utiliser ce serveur DNS. Pour le DNS privé natif d'Android, utiliser le nom d'hôte d'un endpoint DNS-over-TLS correctement configuré et accessible.

Référence : [formats DNS pris en charge par AdGuard Home](https://github.com/AdguardTeam/AdGuardHome/wiki/Hosts-Blocklists).

### Pi-hole

1. Dans l'interface Web, ouvrir les listes de blocage (Lists / Adlists selon la version).
2. Ajouter l'URL de `hosts.txt` et activer la liste pour les groupes de clients souhaités.
3. Actualiser Gravity depuis l'interface ou en exécutant sur le serveur :

```bash
pihole -g
```

4. Configurer le téléphone pour utiliser Pi-hole comme résolveur DNS, via un réseau ou un mécanisme d'accès approprié.

Référence : [documentation officielle de Gravity](https://docs.pi-hole.net/core/pihole-command/).

### RethinkDNS - compatibilité indirecte uniquement

L'ajout d'une URL externe de liste HOSTS dans les listes locales de RethinkDNS n'est pas pris en charge à ce jour. Les règles individuelles de domaines et les listes proposées par RethinkDNS ne constituent pas une importation automatique de cet export.

Pour utiliser cette liste avec RethinkDNS :

1. Importer l'URL de `hosts.txt` dans une instance AdGuard Home.
2. Configurer un endpoint DNS-over-HTTPS (DoH) accessible depuis le téléphone, avec un certificat TLS valide et des restrictions d'accès adaptées.
3. Dans RethinkDNS, configurer un résolveur DNS personnalisé, par exemple `https://dns.example.org/dns-query` (adresse fictive à remplacer).
4. Activer le VPN local de RethinkDNS. Le blocage issu de cette liste et son actualisation sont alors assurés par AdGuard Home.

Ne pas coller l'URL GitHub du fichier HOSTS dans le champ du résolveur DNS : un fichier texte n'est pas un serveur DNS. Cette méthode nécessite un serveur pour exploiter la liste ; elle n'est pas un filtrage intégralement local sur le téléphone.

Références : [demande de prise en charge des listes personnalisées #1354](https://github.com/celzero/rethink-app/issues/1354), [suivi #237](https://github.com/celzero/rethink-app/issues/237), [configuration DNS officielle](https://docs.rethinkdns.com/dns/).

### Particularités d'Android

- Pour un blocage sans serveur externe ni root, utiliser TrackerControl, AdAway ou NetGuard en VPN local.
- Android n'autorise qu'un seul VPN actif par profil utilisateur : ne pas activer simultanément plusieurs de ces applications dans le même profil.
- La publication quotidienne de la liste sur GitHub est indépendante de la fréquence à laquelle chaque client la télécharge.
- En cas de dysfonctionnement d'une application, identifier le domaine bloqué dans les journaux du filtre et n'autoriser que les exceptions nécessaires.

## Transparence : couverture et écarts avec /e/OS

La conversion parcourt tous les champs `hostnames` de tous les traqueurs, sans sélection de catégorie, d'entreprise ou de fournisseur de données. Le format HOSTS est une représentation de noms d'hôtes exacts ; ce n'est pas une reproduction d'Advanced Privacy.

Le moteur actuel d'Advanced Privacy recherche les noms d'hôtes par correspondance exacte dans la base. Il ne développe pas les jokers, les expressions régulières ou les suffixes présents dans `hostnames` en règles de blocage supplémentaires. Les noms d'hôtes concrets déjà présents dans la base sont tous repris lorsqu'ils respectent les critères du convertisseur. Les entrées atypiques sont conservées dans `rejected.txt` pour transparence, sans élargir arbitrairement le filtrage. Certains noms DNS atypiques peuvent être acceptés par des résolveurs particuliers, sans être universellement compatibles avec les lecteurs HOSTS.

La liste ne reproduit ni les règles propres à l'application en dehors de la base, ni son intégration au système, ni les exceptions et décisions de blocage par application. Le comportement effectif dépend du logiciel qui importe la liste.

### Rapports de conversion publics

Les trois fichiers et l'encart de statistiques du README sont générés à partir du même JSON et publiés ensemble par GitHub Actions :

- [hosts.txt](hosts.txt) : domaines utilisables par les logiciels de filtrage.
- [stats.json](stats.json) : révision et SHA-256 de la source, empreinte du HOSTS, date amont, nombres de traqueurs, d'entrées, de répétitions, de normalisations, de collisions et d'exclusions, taux de reprise et répartition des motifs.
- [rejected.txt](rejected.txt) : chaque entrée source exclue (avec échappement JSON), son nombre d'occurrences et la raison précise de son exclusion. Ce fichier est un rapport, **pas une liste à importer dans un bloqueur**.

Ces rapports ne sont pas des preuves d'une efficacité identique au filtrage /e/OS. Les conditions des données tierces décrites dans [NOTICE.md](NOTICE.md) s'appliquent également aux rapports.

### Pourquoi le nombre de règles peut différer

| Écart | Traitement et justification |
| --- | --- |
| Répétitions d'une même entrée | Une seule règle est nécessaire ; les occurrences sont comptées séparément. |
| Casse, points terminaux, noms internationalisés | Normalisation en nom DNS ASCII (IDNA) ; plusieurs entrées distinctes peuvent alors produire le même nom. |
| Motifs génériques (p. ex. `*.example.com`) | Exclusion : HOSTS ne sait pas exprimer un joker et le moteur actuel ne l'interprète pas comme un motif. Le remplacer par le domaine parent modifierait le périmètre de blocage. |
| Entrées commençant par un point (p. ex. `.example.com`) | Exclusion : ce ne sont pas des noms d'hôtes conformes ; elles ne sont pas développées en suffixes par le moteur actuel. Retirer le point initial ou bloquer automatiquement tous les sous-domaines changerait la règle source. |
| URL, chemins et fragments | Exclusion : HOSTS ne sait pas filtrer suivant un chemin HTTP ou un fragment. |
| Adresses IP, noms non conformes ou encodages invalides | Exclusion : le convertisseur attend des noms DNS valides pour limiter les interprétations ambiguës. |
| Métadonnées, associations et catégories de traqueurs | Non exportées : HOSTS ne conserve que les noms d'hôtes. |
| Exceptions par application et comportement du moteur | Dépendent du logiciel client ; le fichier HOSTS ne reproduit pas ces mécanismes ni les autres fonctions d'Advanced Privacy. |

Contrôle comptable à chaque conversion :

```text
Entrées uniques source = domaines exportés + entrées uniques exclues + collisions de normalisation
Occurrences source = entrées uniques source + occurrences répétées
```

Le taux de reprise des entrées source valides est distingué du rapport entre nombre de domaines exportés et nombre d'entrées source uniques. Aucun de ces indicateurs ne représente un taux réel de blocage du pistage. La date de génération amont peut être plus ancienne que le dernier passage quotidien de la pipeline si la source n'a pas changé.

## Contrôle strict du schéma amont

Le fichier [source-schema.json](source-schema.json) est la référence structurelle versionnée. Il inventorie les types JSON et les combinaisons de clés observées à chaque niveau, y compris dans les tableaux, à partir de la révision de référence identifiée par son SHA-256.

Avant toute génération, le convertisseur compare la structure de la nouvelle source à cette référence. Une clé ajoutée ou supprimée, un type nouveau ou absent, ou une nouvelle combinaison de clés provoque un échec explicite. Les changements de valeurs, l'ordre des objets et le nombre d'éléments n'entraînent pas seuls un échec. La comparaison porte sur les structures observées : une variation déjà présente dans la référence reste autorisée.

En cas d'écart, la pipeline échoue avant d'écrire la liste ou ses rapports ; aucun nouveau fichier n'est publié. Le message d'erreur indique les chemins concernés et les structures attendues et observées. Une référence absente ou illisible bloque également la conversion. La référence ne doit pas être acceptée automatiquement à partir de la nouvelle source.

Pour inspecter un nouveau schéma sans publier :

```bash
python3 update.py --inspect-schema > candidate-schema.json
diff -u source-schema.json candidate-schema.json
```

Une modification nécessite une revue humaine des nouvelles structures, de leurs effets sur le filtrage, du convertisseur et des tests avant d'adopter une nouvelle référence. L'empreinte de la référence utilisée figure dans `stats.json`. Le contrôle structurel ne détecte pas un changement de signification des valeurs à structure identique.

## Actualisation et tests

GitHub Actions exécute les tests, contrôle la licence amont, génère l'export chaque jour à 03:15 UTC (ou manuellement) et ne crée un commit que si la liste, ses rapports ou l'encart généré changent. Un changement du texte LICENSE amont exige une revue manuelle. Ce contrôle ne prouve pas à lui seul que les licences tierces n'ont pas changé.

```bash
python3 -m unittest -v
```

Le filtrage exact ne reproduit pas l'identification des entreprises ni toutes les exceptions par application d'Advanced Privacy. Les domaines dont la résolution est réalisée en dehors du mécanisme de filtrage peuvent lui échapper. Tester la compatibilité des applications.

## Licence

Le code original est sous [GPL v3](LICENSE). La base amont est distribuée dans un dépôt sous GPL v3. Les données tierces restent soumises aux conditions respectives de leurs sources, notamment les clauses non commerciales et de partage à l'identique ; lire [NOTICE.md](NOTICE.md). La diffusion de cet export se fait à titre non commercial, sans garantie que toutes les licences des données fusionnées soient compatibles entre elles. Ce projet n'est pas une distribution officielle de /e/OS.
