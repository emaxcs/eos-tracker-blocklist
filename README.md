# Liste de traqueurs /e/OS pour TrackerControl

Convertisseur indépendant de la base de traqueurs d'Advanced Privacy (/e/OS) vers le format HOSTS, utilisable sur GrapheneOS avec TrackerControl ou un filtre DNS compatible. Aucun serveur DNS externe n'est requis pour le filtrage sur le téléphone.

> **Export public non officiel et à but non commercial.** La base est convertie à partir du dépôt public /e/OS, sous GPL v3 ; les conditions des contributions tierces demeurent applicables. Voir [NOTICE.md](NOTICE.md).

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

## TrackerControl (GrapheneOS)

Dans la version complète de TrackerControl, choisir le mode Standard, puis les listes de blocage personnalisées. Les versions actuelles exigent une URL HTTPS directe vers un fichier HOSTS. Ajouter l'URL HTTPS directe ci-dessous et activer l'actualisation automatique des listes. Ne pas utiliser l'URL JSON directement. La liste complète les listes internes, elle ne les remplace pas.

**URL de la liste à saisir dans TrackerControl :**

```text
https://raw.githubusercontent.com/emaxcs/eos-tracker-blocklist/main/hosts.txt
```

Le fichier [hosts.txt](hosts.txt) contient la révision source, l'empreinte SHA-256 du JSON, son horodatage et les notices de provenance.

## Actualisation et tests

GitHub Actions exécute les tests, contrôle la licence amont, génère l'export chaque jour à 03:15 UTC (ou manuellement) et ne crée un commit que si le fichier change. Un changement du texte LICENSE amont exige une revue manuelle. Ce contrôle ne prouve pas à lui seul que les licences tierces n'ont pas changé.

```bash
python3 -m unittest -v
```

Le filtrage exact ne reproduit pas l'identification des entreprises ni toutes les exceptions par application d'Advanced Privacy. Les domaines dont la résolution est réalisée en dehors du mécanisme de filtrage peuvent lui échapper. Tester la compatibilité des applications et du RCS.

## Licence

Le code original est sous [GPL v3](LICENSE). La base amont est distribuée dans un dépôt sous GPL v3. Les données tierces restent soumises aux conditions respectives de leurs sources, notamment les clauses non commerciales et de partage à l'identique ; lire [NOTICE.md](NOTICE.md). La diffusion de cet export se fait à titre non commercial, sans garantie que toutes les licences des données fusionnées soient compatibles entre elles. Ce projet n'est pas une distribution officielle de /e/OS.
