#!/usr/bin/env python3
"""Generate the personal SSH log dataset of one student.

Usage:  python3 gen_logs.py --id <student_number> [--out data] [--servers 16] [--lines 100000]

The same student number always gives exactly the same files.
Each student gets different data, so different results.
"""
import argparse, hashlib, os, random
from datetime import datetime, timedelta, timezone

p = argparse.ArgumentParser()
p.add_argument('--id', required=True, help='your student number')
p.add_argument('--out', default='data')
p.add_argument('--servers', type=int, default=16)
p.add_argument('--lines', type=int, default=100000, help='approximate lines per server')
a = p.parse_args()

seed = int(hashlib.sha256(a.id.strip().encode()).hexdigest()[:16], 16)
R = random.Random(seed)
T0 = datetime(2026, 11, 2, tzinfo=timezone.utc)
SPAN = 7 * 24 * 3600
os.makedirs(a.out, exist_ok=True)

def pub_ip():
    while True:
        x = [R.randint(1, 223), R.randint(0, 255), R.randint(0, 255), R.randint(1, 254)]
        if x[0] not in (10, 127, 172, 192): return '.'.join(map(str, x))

USERS = ['alice', 'bob', 'carol', 'dave', 'eve', 'frank', 'grace', 'heidi', 'ivan', 'judy', 'mallory', 'nadia',
         'omar', 'peggy', 'rachid', 'sara', 'trent', 'victor', 'walter', 'yasmine', 'deploy', 'backup', 'git', 'admin']
BAD = ['root', 'admin', 'test', 'oracle', 'postgres', 'ubuntu', 'user', 'guest', 'ftp', 'pi', 'support', 'mysql']
INVALID = {'test', 'oracle', 'ubuntu', 'user', 'guest', 'ftp', 'pi', 'support', 'mysql'}
NOISE_IPS = [pub_ip() for _ in range(25000)]

# Time-of-day profiles (UTC): bots and attacks are busier at night, employees log in by day.
import bisect
NIGHT = [3.0, 3.5, 4.0, 4.0, 3.5, 2.5, 1.5, 1.0, 1.0, 1.0, 1.0, 1.0,
         1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.2, 1.5, 2.0, 2.5]
DAY = [0.1, 0.05, 0.05, 0.05, 0.05, 0.1, 0.3, 1.0, 3.0, 4.0, 4.0, 3.5,
       2.5, 3.5, 4.0, 4.0, 3.5, 2.5, 1.5, 0.8, 0.5, 0.3, 0.2, 0.1]
def _cum(w):
    c, s = [], 0.0
    for v in w: s += v; c.append(s)
    return c
CN, CD = _cum(NIGHT), _cum(DAY)
def at(cum, last_day=7, margin=0):
    # random time in the 7-day span, hour of day drawn from the profile
    d = R.randrange(last_day); h = bisect.bisect(cum, R.random() * cum[-1])
    return d * 86400 + h * 3600 + R.uniform(0, 3600 - margin)
def attack_start(margin):
    # 85 % of brute-force attacks start between 00:00 and 05:59 UTC
    if R.random() < 0.85: return R.randrange(7) * 86400 + R.uniform(0, 6 * 3600 - margin)
    return R.uniform(0, SPAN - margin)
LAN = ['10.%d.%d.%d' % (R.randint(0, 3), R.randint(0, 255), R.randint(2, 254)) for _ in range(400)]

campaigns = []           # brute force: (server, ip, start, n, compromise_user, min_gap, max_gap)
for _ in range(R.randint(18, 35)):    # fast attacks
    srv = R.randrange(a.servers); ip = pub_ip()
    user = R.choice(['root', 'admin', 'backup', 'deploy', 'git']) if R.random() < 0.25 else None
    campaigns.append((srv, ip, attack_start(3600), R.randint(30, 400), user, 0.3, 3.0))
for srv, ip, t, n, u, g0, g1 in list(campaigns):  # some attackers hit several servers
    if R.random() < 0.3:
        campaigns.append((R.randrange(a.servers), ip, attack_start(3600), R.randint(30, 200), None, 0.3, 3.0))
for _ in range(R.randint(10, 20)):    # medium-speed attacks: caught or not depending on the rule
    user = R.choice(['root', 'admin', 'backup']) if R.random() < 0.3 else None
    g = R.uniform(2.0, 8.0)
    campaigns.append((R.randrange(a.servers), pub_ip(), attack_start(7200), R.randint(25, 120), user, g * 0.6, g * 1.4))
slow = [(R.randrange(a.servers), pub_ip(), R.uniform(0, SPAN / 2), R.randint(150, 600)) for _ in range(R.randint(5, 10))]

def ts(sec): return (T0 + timedelta(seconds=int(sec))).strftime('%Y-%m-%dT%H:%M:%SZ')
def pid(): return R.randint(1000, 65000)
def port(): return R.randint(30000, 65000)
def failed(user, ip):
    inv = 'invalid user ' if user in INVALID else ''
    return 'sshd[%d]: Failed password for %s%s from %s port %d ssh2' % (pid(), inv, user, ip, port())

for s in range(a.servers):
    host = 'srv-%02d' % (s + 1)
    ev = []
    for srv, ip, t, n, u, g0, g1 in campaigns:
        if srv != s: continue
        for _ in range(n):
            t += R.uniform(g0, g1); ev.append((t, failed(R.choice(BAD), ip)))
        if u:
            t += R.uniform(1, 20)
            ev.append((t, 'sshd[%d]: Accepted password for %s from %s port %d ssh2' % (pid(), u, ip, port())))
    for srv, ip, t, n in slow:
        if srv != s: continue
        for _ in range(n):
            t += R.uniform(240, 900)
            if t < SPAN: ev.append((t, failed(R.choice(BAD), ip)))
    while len(ev) < a.lines:
        r = R.random()
        t = at(CN, margin=600) if r < 0.40 else (at(CD) if r < 0.75 else R.uniform(0, SPAN))
        if r < 0.40:                       # internet noise: a few failures (busier at night)
            ip = R.choice(NOISE_IPS)
            for _ in range(R.randint(1, 4)):
                t += R.uniform(2, 120); ev.append((t, failed(R.choice(BAD), ip)))
            ev.append((t + 1, 'sshd[%d]: Connection closed by %s port %d [preauth]' % (pid(), ip, port())))
        elif r < 0.75:                     # legitimate logins (by day), sometimes a typo first
            u = R.choice(USERS); ip = R.choice(LAN)
            if R.random() < 0.15:
                ev.append((t, failed(u, ip))); t += R.uniform(3, 15)
            ev.append((t, 'sshd[%d]: Accepted publickey for %s from %s port %d ssh2' % (pid(), u, ip, port())))
            ev.append((t + R.uniform(60, 7200), 'sshd[%d]: Disconnected from user %s %s port %d' % (pid(), u, ip, port())))
        else:                              # cron noise
            ev.append((t, 'CRON[%d]: pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)' % pid()))
    ev = [e for e in ev if e[0] < SPAN]
    ev.sort(key=lambda e: e[0])
    with open(os.path.join(a.out, host + '.log'), 'w') as f:
        for t, msg in ev: f.write('%s %s %s\n' % (ts(t), host, msg))
print('dataset for student %s written to %s/ (%d servers)' % (a.id, a.out, a.servers))
