#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Convertir les noms d'hôtes de la base /e/OS en fichier HOSTS."""
import argparse
import datetime as dt
import ipaddress
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.request import Request, urlopen

SOURCE = "https://gitlab.e.foundation/e/os/tracker-list/-/raw/main/list/e_trackers.json"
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


def convert(data):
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
    header = [
        "# /e/OS Advanced Privacy - export HOSTS non officiel",
        "# Source : " + SOURCE,
        "# Génération amont : " + date.isoformat(),
        "# Transformation : noms d'hôtes normalisés et dédupliqués ; motifs exclus",
        "# Les droits sur les données demeurent soumis aux conditions de leurs sources.",
        "# Voir NOTICE.md : https://github.com/emaxcs/eos-tracker-blocklist/blob/main/NOTICE.md",
        f"# Domaines : {len(domains)} ; entrées exclues : {len(rejected)}",
    ]
    content = "\n".join(header + [f"0.0.0.0 {host}" for host in sorted(domains)]) + "\n"
    return content, len(domains), len(rejected)


def download():
    req = Request(SOURCE, headers={"User-Agent": "eos-tracker-blocklist/1.0"})
    with urlopen(req, timeout=60) as response:
        if not response.geturl().startswith("https://"):
            raise ValueError("redirection non HTTPS")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("fichier source trop volumineux")
    return json.loads(raw)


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
        data = json.loads(args.input.read_bytes())
    else:
        data = download()
    content, count, rejected = convert(data)
    write_atomic(args.output, content, count)
    print(f"{count} domaines ; {rejected} entrées exclues.")


if __name__ == "__main__":
    main()
