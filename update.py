#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Convertir les noms d'hôtes de la base /e/OS en fichier HOSTS."""
import argparse
import datetime as dt
import hashlib
import ipaddress
import json
import os
from pathlib import Path
from collections import Counter
import re
import tempfile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

BASE = "https://gitlab.e.foundation/e/os/tracker-list"
SOURCE = BASE + "/-/raw/main/list/e_trackers.json"
COMMITS = ("https://gitlab.e.foundation/api/v4/projects/1183/repository/commits"
           "?path=list%2Fe_trackers.json&ref_name=main&per_page=1")
LICENSE_SHA256 = "8b1ba204bb69a0ade2bfcf65ef294a920f6bb361b317dba43c7ef29d96332b9b"
MAX_BYTES = 8 * 1024 * 1024
MIN_DOMAINS = 1000
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")



def parse_source(raw):
    def unique_keys(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"clé JSON dupliquée : {key!r}")
            obj[key] = value
        return obj

    def reject_constant(value):
        raise ValueError(f"constante JSON non standard : {value}")

    return json.loads(raw, object_pairs_hook=unique_keys, parse_constant=reject_constant)


def schema_structure(data):
    """Inventaire strict des types et combinaisons de clés, indépendant des valeurs."""
    observed = {}

    def visit(value, path):
        types, keysets = observed.setdefault(path, (set(), set()))
        kind = {dict: "object", list: "array", str: "string", bool: "boolean",
                int: "integer", float: "number", type(None): "null"}[type(value)]
        types.add(kind)
        if isinstance(value, dict):
            keysets.add(tuple(sorted(value)))
            for key, child in value.items():
                # Échapper aussi le joker réservé aux éléments de tableau.
                token = key.replace("~", "~0").replace("/", "~1").replace("*", "~2")
                visit(child, path + "/" + token)
        elif isinstance(value, list):
            for child in value:
                visit(child, path + "/*")

    visit(data, "$")
    return {
        path: {"types": sorted(types), "object_keysets": [list(keys) for keys in sorted(keysets)]}
        for path, (types, keysets) in sorted(observed.items())
    }


def schema_manifest(data, revision, digest):
    return {"schema_version": 1, "source_revision": revision, "source_sha256": digest,
            "structure": schema_structure(data)}


def verify_schema(data, baseline):
    if not isinstance(baseline, dict) or baseline.get("schema_version") != 1:
        raise ValueError("référence de schéma absente ou invalide")
    expected = baseline.get("structure")
    if not isinstance(expected, dict) or "$" not in expected:
        raise ValueError("structure du schéma de référence invalide")
    actual = schema_structure(data)
    if actual == expected:
        return
    changes = []
    for path in sorted(set(actual) | set(expected)):
        before, after = expected.get(path), actual.get(path)
        if before != after:
            changes.append(f"{path}: attendu {before!r}, observé {after!r}")
    raise ValueError("schéma JSON amont modifié : revue manuelle nécessaire\n"
                     + "\n".join(changes[:50])
                     + (f"\n... {len(changes) - 50} autres écarts" if len(changes) > 50 else ""))



def normalize(entry):
    if not isinstance(entry, str):
        raise ValueError("nom d'hôte non textuel")
    if "*" in entry:
        raise ValueError("motif générique incompatible avec HOSTS")
    if entry.startswith("."):
        raise ValueError("point initial : motif de suffixe possible, non représentable en HOSTS")
    if any(char in entry for char in "/?#"):
        raise ValueError("URL, chemin ou fragment incompatible avec HOSTS")
    try:
        host = entry.lower().rstrip(".").encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ValueError("encodage IDNA invalide") from exc
    if len(host) > 253 or "." not in host or not all(
        LABEL.fullmatch(part) for part in host.split(".")
    ):
        raise ValueError("nom d'hôte non conforme")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return host
    raise ValueError("adresse IP exclue")


def convert_with_report(data, revision=None, digest=None):
    trackers = data["trackers"]
    timestamp = data["createdAt"]
    if not isinstance(trackers, list) or not trackers:
        raise ValueError("liste de traqueurs vide ou incorrecte")
    date = dt.datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if date.tzinfo is None:
        raise ValueError("horodatage sans fuseau")
    domains, rejected, accepted = set(), {}, {}
    occurrences = Counter()
    for tracker in trackers:
        entries = tracker["hostnames"]
        if not isinstance(entries, list):
            raise ValueError("hostnames doit être un tableau")
        for entry in entries:
            if not isinstance(entry, str):
                raise ValueError("nom d'hôte non textuel")
            occurrences[entry] += 1
            try:
                host = normalize(entry)
                domains.add(host)
                accepted[entry] = host
            except ValueError as exc:
                rejected[entry] = str(exc)
    if len(domains) < MIN_DOMAINS:
        raise ValueError(f"liste anormalement petite : {len(domains)} domaines")
    if revision is not None and not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("révision amont invalide")
    if digest is not None and not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("empreinte SHA-256 invalide")
    source = f"{BASE}/-/raw/{revision}/list/e_trackers.json" if revision else SOURCE
    header = [
        "# /e/OS Advanced Privacy - export HOSTS non officiel",
        "# Source : " + source,
        "# Révision amont : " + (revision or "non spécifiée (entrée locale)"),
        "# SHA-256 du JSON : " + (digest or "non spécifiée"),
        "# Base publiée par e Foundation : https://gitlab.e.foundation/e/os/tracker-list",
        "# Licence du dépôt amont : GPL v3 ; données tierces : voir la notice ci-dessous.",
        "# Contributions : Exodus Privacy, WhoTracks.Me / Ghostery GmbH, StevenBlack et leurs sources.",
        "# Conditions tierces : ODbL 1.0 / DBCL 1.0, CC BY-NC-SA 4.0 et autres licences applicables.",
        "# Redistribution de cet export à titre non commercial ; droits tiers réservés.",
        "# Génération amont : " + date.isoformat(),
        "# Transformation : noms d'hôtes normalisés et dédupliqués ; motifs exclus",
        "# Les droits sur les données demeurent soumis aux conditions de leurs sources.",
        "# Notices : https://github.com/emaxcs/eos-tracker-blocklist/blob/main/NOTICE.md",
        "# Convertisseur GPL-3.0-only : https://github.com/emaxcs/eos-tracker-blocklist",
        "# Licence : https://github.com/emaxcs/eos-tracker-blocklist/blob/main/LICENSE",
        f"# Domaines : {len(domains)} ; entrées exclues : {len(rejected)}",
    ]
    content = "\n".join(header + [f"0.0.0.0 {host}" for host in sorted(domains)]) + "\n"
    # Comptabiliser séparément répétitions, normalisation et exclusions.
    distinct = len(occurrences)
    report = {
        "schema_version": 1,
        "source_url": source,
        "source_revision": revision,
        "source_sha256": digest,
        "source_created_at": date.isoformat(),
        "hosts_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "notice_url": "https://github.com/emaxcs/eos-tracker-blocklist/blob/main/NOTICE.md",
        "source_trackers": len(trackers),
        "source_hostname_occurrences": sum(occurrences.values()),
        "source_unique_entries": distinct,
        "duplicate_occurrences": sum(occurrences.values()) - distinct,
        "accepted_unique_source_entries": len(accepted),
        "normalized_unique_source_entries": sum(a != b for a, b in accepted.items()),
        "normalization_collisions": len(accepted) - len(domains),
        "exported_unique_domains": len(domains),
        "rejected_unique_entries": len(rejected),
        "rejected_occurrences": sum(occurrences[e] for e in rejected),
        "rejections_by_reason": dict(sorted(Counter(rejected.values()).items())),
        "accepted_source_entries_percent": round(100 * len(accepted) / distinct, 4),
        "exported_domains_per_unique_entry_percent": round(100 * len(domains) / distinct, 4),
    }
    if distinct != len(domains) + len(rejected) + report["normalization_collisions"]:
        raise ValueError("écart de comptabilisation inattendu")
    rejected_lines = [
        "# /e/OS Advanced Privacy - entrées exclues de l'export HOSTS",
        "# Source : " + source,
        "# SHA-256 du JSON : " + (digest or "non spécifiée"),
        "# Génération amont : " + date.isoformat(),
        "# Données tierces : conditions applicables, diffusion non commerciale.",
        "# Notices : " + report["notice_url"],
        "# Format : entrée JSON échappée, nombre d'occurrences, motif (séparés par tabulations).",
        f"# Entrées uniques exclues : {len(rejected)}",
    ]
    rejected_lines.extend(
        f"{json.dumps(entry, ensure_ascii=True)}\t{occurrences[entry]}\t{rejected[entry]}"
        for entry in sorted(rejected)
    )
    return content, report, "\n".join(rejected_lines) + "\n"


def convert(data, revision=None, digest=None):
    content, report, _ = convert_with_report(data, revision, digest)
    return content, report["exported_unique_domains"], report["rejected_unique_entries"]


def fetch(url, max_bytes=MAX_BYTES):
    requested = urlsplit(url)
    if requested.scheme != "https" or requested.netloc != "gitlab.e.foundation":
        raise ValueError("source non autorisée")
    req = Request(url, headers={"User-Agent": "eos-tracker-blocklist/1.1"})
    with urlopen(req, timeout=60) as response:
        resolved = urlsplit(response.geturl())
        if resolved.scheme != "https" or resolved.netloc != requested.netloc:
            raise ValueError("redirection vers une source non autorisée")
        raw = response.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("fichier source trop volumineux")
    return raw


def verify_license(revision):
    for ref in (revision, "main"):
        raw = fetch(f"{BASE}/-/raw/{ref}/LICENSE", 128 * 1024)
        if hashlib.sha256(raw).hexdigest() != LICENSE_SHA256:
            raise ValueError("licence du dépôt amont modifiée : revue manuelle nécessaire")


def download():
    commits = json.loads(fetch(COMMITS, 256 * 1024))
    revision = commits[0]["id"]
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("révision amont invalide")
    verify_license(revision)
    raw = fetch(f"{BASE}/-/raw/{revision}/list/e_trackers.json")
    return raw, revision


def write_atomic(path, content, count=None):
    if path.exists() and count is not None:
        previous = sum(line.startswith("0.0.0.0 ") for line in path.read_text().splitlines())
        if previous and count < previous * 0.7:
            raise ValueError("baisse de plus de 30 % : ancienne liste conservée")
        if path.read_text(encoding="utf-8") == content:
            print("Liste inchangée.")
            return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".hosts-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as out:
            out.write(content)
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)



README_START = "<!-- BEGIN GENERATED TRANSPARENCY -->"
README_END = "<!-- END GENERATED TRANSPARENCY -->"


def readme_with_stats(readme, report):
    """Mettre à jour uniquement l'encart généré et conserver la documentation manuelle."""
    if readme.count(README_START) != 1 or readme.count(README_END) != 1:
        raise ValueError("marqueurs de transparence absents ou dupliqués")
    start = readme.index(README_START) + len(README_START)
    end = readme.index(README_END)
    if start >= end:
        raise ValueError("marqueurs de transparence inversés")

    def count(key):
        return f"{report[key]:,}".replace(",", " ")

    def percent(key):
        return f"{report[key]:.4f}".replace(".", ",") + " %"

    revision = report["source_revision"]
    date = dt.datetime.fromisoformat(report["source_created_at"]).astimezone(dt.timezone.utc)
    rows = [
        f"Date de génération de la source : **{date.strftime('%d/%m/%Y à %H:%M UTC')}**",
        "",
        f"Révision GitLab : [{revision[:12]}]({report['source_url']})" if revision
        else "Révision GitLab : non spécifiée (entrée locale)",
        "",
        "| Indicateur | Valeur |",
        "| --- | ---: |",
    ]
    for label, key in [
        ("Traqueurs référencés", "source_trackers"),
        ("Occurrences totales de noms d'hôtes", "source_hostname_occurrences"),
        ("Occurrences répétées", "duplicate_occurrences"),
        ("Entrées uniques amont", "source_unique_entries"),
        ("Entrées uniques acceptées", "accepted_unique_source_entries"),
        ("Entrées normalisées", "normalized_unique_source_entries"),
        ("Collisions de normalisation", "normalization_collisions"),
        ("Domaines uniques exportés", "exported_unique_domains"),
        ("Entrées uniques exclues", "rejected_unique_entries"),
        ("Occurrences d'entrées exclues", "rejected_occurrences"),
    ]:
        rows.append(f"| {label} | {count(key)} |")
    rows.extend([
        f"| Taux de reprise des entrées uniques | {percent('accepted_source_entries_percent')} |",
        f"| Domaines exportés / entrées uniques | {percent('exported_domains_per_unique_entry_percent')} |",
        "",
        "### Répartition des exclusions",
        "",
        "| Motif | Entrées uniques |",
        "| --- | ---: |",
    ])
    reasons = report["rejections_by_reason"]
    if sum(reasons.values()) != report["rejected_unique_entries"]:
        raise ValueError("répartition des exclusions incohérente")
    for reason, number in sorted(reasons.items(), key=lambda item: (-item[1], item[0])):
        formatted = f"{number:,}".replace(",", " ")
        rows.append(f"| {reason} | {formatted} |")
    if not reasons:
        rows.append("| Aucune exclusion | 0 |")
    rows.extend([
        "",
        "Détail exhaustif : [rejected.txt](rejected.txt). "
        "Statistiques et empreintes : [stats.json](stats.json).",
    ])
    return readme[:start] + "\n\n" + "\n".join(rows) + "\n\n" + readme[end:]



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="JSON déjà téléchargé (facultatif)")
    parser.add_argument("--output", type=Path, help="fichier HOSTS de destination")
    parser.add_argument("--schema", type=Path, default=Path(__file__).with_name("source-schema.json"),
                        help="schéma de référence versionné")
    parser.add_argument("--readme", type=Path, help="actualiser l’encart de transparence du README")
    parser.add_argument("--inspect-schema", action="store_true",
                        help="afficher le schéma observé, sans générer ni publier la liste")

    args = parser.parse_args()
    if args.inspect_schema == bool(args.output):
        parser.error("choisir --output ou --inspect-schema")
    if args.readme and not args.output:
        parser.error("--readme nécessite --output")
    if args.input:
        if args.input.stat().st_size > MAX_BYTES:
            raise ValueError("fichier source trop volumineux")
        raw, revision = args.input.read_bytes(), None
    else:
        raw, revision = download()
    data = parse_source(raw)
    digest = hashlib.sha256(raw).hexdigest()
    if args.inspect_schema:
        print(json.dumps(schema_manifest(data, revision, digest),
                         ensure_ascii=False, indent=2, sort_keys=True))
        return
    if args.output.name in {"stats.json", "rejected.txt", "source-schema.json"}:
        parser.error("--output ne peut pas écraser un rapport ou le schéma")
    schema_raw = args.schema.read_bytes()
    verify_schema(data, parse_source(schema_raw))
    content, report, rejected_text = convert_with_report(data, revision, digest)
    report["source_schema_sha256"] = hashlib.sha256(schema_raw).hexdigest()
    print("Schéma JSON amont conforme à la référence.")
    stats_text = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    updated_readme = None
    if args.readme:
        protected = [args.output, args.output.with_name("stats.json"),
                     args.output.with_name("rejected.txt"), args.schema]
        if args.input:
            protected.append(args.input)
        if args.readme.resolve() in {path.resolve() for path in protected}:
            parser.error("--readme doit désigner un fichier distinct")
        updated_readme = readme_with_stats(args.readme.read_text(encoding="utf-8"), report)
    count = report["exported_unique_domains"]
    rejected = report["rejected_unique_entries"]
    # Ne produire les rapports qu'après le contrôle de sécurité de la liste.
    write_atomic(args.output, content, count)
    write_atomic(args.output.with_name("stats.json"), stats_text)
    write_atomic(args.output.with_name("rejected.txt"), rejected_text)
    if args.readme:
        write_atomic(args.readme, updated_readme)
    print(f"{count} domaines ; {rejected} entrées exclues ; rapports générés.")


if __name__ == "__main__":
    main()
