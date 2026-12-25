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


def normalize(entry):
    if not isinstance(entry, str):
        raise ValueError("nom d'hôte non textuel")
    host = entry.lower().rstrip(".").encode("idna").decode("ascii")
    if len(host) > 253 or "." not in host or not all(
        LABEL.fullmatch(part) for part in host.split(".")
    ):
        raise ValueError("nom d'hôte non conforme")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return host
    raise ValueError("adresse IP exclue")


def convert(data, revision=None, digest=None):
    trackers = data["trackers"]
    timestamp = data["createdAt"]
    if not isinstance(trackers, list) or not trackers:
        raise ValueError("liste de traqueurs vide ou incorrecte")
    date = dt.datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if date.tzinfo is None:
        raise ValueError("horodatage sans fuseau")
    domains, rejected = set(), set()
    for tracker in trackers:
        entries = tracker["hostnames"]
        if not isinstance(entries, list):
            raise ValueError("hostnames doit être un tableau")
        for entry in entries:
            if not isinstance(entry, str):
                raise ValueError("nom d'hôte non textuel")
            try:
                domains.add(normalize(entry))
            except (ValueError, UnicodeError):
                rejected.add(entry)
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
    return content, len(domains), len(rejected)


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


def write_atomic(path, content, count):
    if path.exists():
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="JSON déjà téléchargé (facultatif)")
    parser.add_argument("--output", type=Path, required=True, help="fichier HOSTS de destination")
    args = parser.parse_args()
    if args.input:
        if args.input.stat().st_size > MAX_BYTES:
            raise ValueError("fichier source trop volumineux")
        raw, revision = args.input.read_bytes(), None
    else:
        raw, revision = download()
    content, count, rejected = convert(
        json.loads(raw), revision, hashlib.sha256(raw).hexdigest()
    )
    write_atomic(args.output, content, count)
    print(f"{count} domaines ; {rejected} entrées exclues.")


if __name__ == "__main__":
    main()
