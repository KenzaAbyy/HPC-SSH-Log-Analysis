#!/usr/bin/env python3
import json
import re
import sys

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
    """Retourne les champs d'une ligne de log, ou None si elle n'est pas reconnue."""
    match = PATTERN.match(line)
    if match is None:
        return None
    return match.groupdict()


def main():
    if len(sys.argv) != 2:
        sys.exit(f"Usage : {sys.argv[0]} fichier_de_logs")

    with open(sys.argv[1], "r", encoding="utf-8") as fichier:
        for line in fichier:
            evenement = parse_line(line)
            if evenement is not None:
                print(json.dumps(evenement))


if __name__ == "__main__":
    main()
