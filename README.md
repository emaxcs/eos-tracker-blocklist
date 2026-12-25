# Liste de traqueurs /e/OS pour TrackerControl

Convertisseur indépendant de la base de traqueurs d'Advanced Privacy (/e/OS) vers le format HOSTS, utilisable sur GrapheneOS avec TrackerControl ou un filtre DNS compatible. Aucun serveur DNS externe n'est requis pour le filtrage sur le téléphone.

> **Publication publique de la base suspendue.** Les licences des données fusionnées ne sont pas toutes identiques. Ce dépôt publie le code du convertisseur et valide automatiquement la source, mais ne republie pas les données jusqu'à clarification des droits. Voir [NOTICE.md](NOTICE.md).

## Fonctionnement

1. Téléchargement HTTPS de la [base officielle](https://gitlab.e.foundation/e/os/tracker-list/-/raw/main/list/e_trackers.json).
2. Vérification du JSON et extraction des champs `hostnames`.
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

Le fichier est ignoré par Git pour éviter une publication accidentelle. Exemple synthétique de format :

```text
0.0.0.0 example.com
0.0.0.0 sub.example.com
```

## TrackerControl (GrapheneOS)

Dans la version complète de TrackerControl, choisir le mode Standard, puis les listes de blocage personnalisées. Les versions actuelles exigent une URL HTTPS directe vers un fichier HOSTS. Pour un usage personnel, héberger l'export sur un service HTTPS dont l'accès est limité à ses propres appareils, par exemple via un réseau privé. Ne pas utiliser l'URL JSON directement. La liste complète les listes internes, elle ne les remplace pas.

Si les conditions de redistribution sont clarifiées, une éventuelle URL publique pourra être :

```text
https://raw.githubusercontent.com/emaxcs/eos-tracker-blocklist/main/hosts.txt
```

**Cette URL n'est pas publiée à ce jour.**

## Actualisation et tests

GitHub Actions exécute les tests et valide l'export chaque jour à 03:15 UTC (ou manuellement). Aucun fichier de données n'est envoyé vers GitHub ni conservé en tant qu'artefact de CI.

```bash
python3 -m unittest -v
```

Le filtrage exact ne reproduit pas l'identification des entreprises ni toutes les exceptions par application d'Advanced Privacy. Les domaines dont la résolution est réalisée en dehors du mécanisme de filtrage peuvent lui échapper. Tester la compatibilité des applications et du RCS.

## Licence

Le code original est sous [GPL v3](LICENSE). Les données restent soumises aux conditions de leurs sources ; lire [NOTICE.md](NOTICE.md). Ce projet n'est pas une distribution officielle de /e/OS.
