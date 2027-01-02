
#!/usr/bin/env python3
import argparse
import json
import re
from collections import Counter
from datetime import datetime, timezone

PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"(?P<server>\S+)\s+"
    r"sshd\[\d+\]:\s+"
    r"(?P<status>Failed|Accepted)\s+"
    r"(?P<method>password|publickey)\s+"
    r"for\s+(?:invalid user\s+)?(?P<user>\S+)\s+"
    r"from\s+(?P<ip>\S+)\s+"
    r"port\s+\d+"
)


def parse_line(line):
    """Extrait les champs utiles d'une ligne de log."""
    match = PATTERN.match(line)
    if match is None:
        return None
    return match.groupdict()


def vers_unix(texte):
    """Convertit un timestamp ISO 8601 en secondes Unix."""
    return int(datetime.fromisoformat(
        texte.replace("Z", "+00:00")
    ).timestamp())


def vers_texte(secondes):
    """Convertit des secondes Unix en date UTC."""
    date = datetime.fromtimestamp(secondes, tz=timezone.utc)
    return date.strftime(
        "%Y-%m-%dT%H:%M:%S" if date.second
        else "%Y-%m-%dT%H:%M"
    )


def analyser(chemin, seuil, fenetre):
    """Analyse un fichier de logs et retourne le résultat partiel."""

    failed = 0
    accepted = 0
    servers = set()
    ip_counts = Counter()
    window_counts = Counter()
    accepted_events = []
    hourly_failures = [0] * 24

    # Lecture du fichier : Q1, Q2, Q5 et préparation de Q3, Q4
    with open(chemin, "r", encoding="utf-8") as fichier:
        for line in fichier:
            evenement = parse_line(line)

            if evenement is None:
                continue

            servers.add(evenement["server"])

            if evenement["status"] == "Failed":
                failed += 1

                ip_counts[evenement["ip"]] += 1

                timestamp = vers_unix(evenement["timestamp"])
                debut = timestamp - (timestamp % fenetre)

                window_counts[
                    (evenement["server"], evenement["ip"], debut)
                ] += 1

                hourly_failures[
                    int(evenement["timestamp"][11:13])
                ] += 1

            else:
                accepted += 1
                accepted_events.append(evenement)

    # Q3 : première fenêtre de détection par couple serveur/IP
    attaques = {}

    for (server, ip, debut), total in window_counts.items():
        if total >= seuil:
            cle = (server, ip)

            if cle not in attaques or debut < attaques[cle]:
                attaques[cle] = debut

    # Q4 : identification des comptes compromis
    comptes = {}

    for evenement in accepted_events:
        cle = (evenement["server"], evenement["ip"])
        timestamp = evenement["timestamp"]

        if cle in attaques and vers_unix(timestamp) >= attaques[cle]:
            cle_compte = (*cle, evenement["user"])

            if cle_compte not in comptes or timestamp < comptes[cle_compte]:
                comptes[cle_compte] = timestamp

    # Construction du résultat partiel
    return {
        "server": ",".join(sorted(servers)),
        "failed": failed,
        "accepted": accepted,
        "ip_counts": dict(ip_counts),

        "brute_force": [
            {
                "server": server,
                "ip": ip,
                "first_minute": vers_texte(debut)
            }
            for (server, ip), debut in sorted(attaques.items())
        ],

        "compromised_accounts": [
            {
                "server": server,
                "ip": ip,
                "user": user,
                "timestamp": timestamp
            }
            for (server, ip, user), timestamp in sorted(comptes.items())
        ],

        "hourly_failures": hourly_failures,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Analyse d'un fichier de logs SSH"
    )

    parser.add_argument(
        "fichier",
        help="fichier de logs à analyser"
    )

    parser.add_argument(
        "--seuil",
        type=int,
        default=20,
        help="échecs par fenêtre déclenchant la détection"
    )

    parser.add_argument(
        "--fenetre",
        type=int,
        default=60,
        help="durée de la fenêtre en secondes"
    )

    args = parser.parse_args()

    if args.seuil < 1 or args.fenetre < 1:
        parser.error(
            "--seuil et --fenetre doivent être supérieurs à 0"
        )

    print(json.dumps(
        analyser(args.fichier, args.seuil, args.fenetre),
        indent=4
    ))


if __name__ == "__main__":
    main()

