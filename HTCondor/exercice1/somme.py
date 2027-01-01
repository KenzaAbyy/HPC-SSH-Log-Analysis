#!/usr/bin/env python3
import socket
import sys
import time

# Récupérer N depuis les arguments
if len(sys.argv) != 2:
    sys.exit(f"Usage : {sys.argv[0]} N")

n = int(sys.argv[1])

# Calculer la somme avec une boucle
debut = time.perf_counter()

somme = 0
for i in range(1, n + 1):
    somme += i

duree = time.perf_counter() - debut

# Afficher les résultats
print(f"N        : {n}")
print(f"Somme    : {somme}")
print(f"Hostname : {socket.gethostname()}")
print(f"Durée    : {duree:.6f} secondes")
