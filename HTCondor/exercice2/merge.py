#!/usr/bin/env python3
import argparse
import json
from collections import Counter
from pathlib import Path


def fusionner(repertoire, attendus):
    """Agrège les résultats partiels de tous les serveurs."""
    fichiers = sorted(Path(repertoire).glob("partial_*.json"))
    if len(fichiers) != attendus:
        raise SystemExit(
            f"Erreur : {len(fichiers)} fichiers partiels trouvés, {attendus} attendus."
        )

    failed = 0
    accepted = 0
    serveurs = set()
    ip_counts = Counter()
    attaques = []
    comptes = []
    hourly_failures = [0] * 24

    for fichier in fichiers:
        try:
            with open(fichier, "r", encoding="utf-8") as f:
                d = json.load(f)

            if d["server"] in serveurs:
                raise ValueError(f"serveur {d['server']} présent deux fois")
            serveurs.add(d["server"])
            if len(d["hourly_failures"]) != 24:
                raise ValueError("hourly_failures ne contient pas 24 valeurs")

            failed += d["failed"]
            accepted += d["accepted"]
            ip_counts.update(d["ip_counts"])
            attaques.extend(d["brute_force"])
            # Le timestamp est obligatoire pour la sortie Q4
            comptes.extend(
                (c["server"], c["ip"], c["user"], c["timestamp"])
                for c in d["compromised_accounts"]
            )
            for heure in range(24):
                hourly_failures[heure] += d["hourly_failures"][heure]
        except (ValueError, KeyError) as erreur:
            raise SystemExit(f"Erreur dans {fichier} : {erreur!r}")

    # Contrôles de cohérence
    if not (sum(ip_counts.values()) == sum(hourly_failures) == failed):
        raise SystemExit("Erreur : les totaux Q1, Q2 et Q5 ne concordent pas.")

    attaques.sort(key=lambda a: (a["server"], a["ip"]))
    comptes.sort()

    return failed, accepted, ip_counts, attaques, comptes, hourly_failures


def ecrire(sortie, failed, accepted, ip_counts, attaques, comptes, hourly_failures):
    """Écrit le fichier final au format demandé."""
    top10 = sorted(ip_counts.items(), key=lambda x: (-x[1], x[0]))[:10]

    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", encoding="utf-8") as f:
        f.write(f"Q1 failed={failed} accepted={accepted}\n")
        for ip, nombre in top10:
            f.write(f"Q2 {ip} {nombre}\n")
        f.write(f"Q3 count={len(attaques)}\n")
        for a in attaques:
            f.write(f"Q3 {a['server']} {a['ip']} {a['first_minute']}\n")
        f.write(f"Q4 count={len(comptes)}\n")
        for server, ip, user, horodatage in comptes:
            f.write(f"Q4 {server} {ip} {user} {horodatage}\n")
        f.write("Q5 " + " ".join(map(str, hourly_failures)) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Fusion des résultats partiels")
    parser.add_argument("repertoire", help="dossier contenant les partial_*.json")
    parser.add_argument("sortie", help="chemin du fichier final")
    parser.add_argument("--attendus", type=int, default=16,
                        help="nombre de fichiers partiels attendus (défaut : 16)")
    args = parser.parse_args()

    ecrire(args.sortie, *fusionner(args.repertoire, args.attendus))


if __name__ == "__main__":
    main()
