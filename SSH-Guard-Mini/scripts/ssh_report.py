#!/usr/bin/env python3
"""SSH-Guard-Mini: report failed SSH logins from journald. Run with sudo."""
import json
import re
import subprocess
from collections import Counter

# Groups: message type, username, source IP
FAILED = re.compile(
    r"^(Invalid user|Failed \S+ for(?: invalid user)?|"
    r"(?:Connection (?:closed|reset) by|Disconnected from) (?:invalid|authenticating) user)"
    r" (.*) ([0-9a-fA-F.:]+) port \d+(?: ssh2.*| \[preauth\])?$"
)


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def failed_connections():
    """One entry per sshd process, so a connection is not counted twice."""
    found = {}
    logs = run("journalctl", "_COMM=sshd", "_COMM=sshd-session", "-o", "json", "--no-pager")
    for line in logs.splitlines():
        entry = json.loads(line)
        message = entry.get("MESSAGE")
        match = isinstance(message, str) and FAILED.match(message)
        if match:
            kind, user, ip = match.groups()
            if kind.startswith(("Invalid", "Failed")):
                user = user.removesuffix(" from")
            found[(entry.get("_BOOT_ID"), entry.get("_PID"))] = (ip, user)
    return list(found.values())


def banned_ips():
    for line in run("fail2ban-client", "status", "sshd").splitlines():
        if "Banned IP list:" in line:
            return line.split(":", 1)[1].split()
    return []


def show(title, counter):
    print(f"\n{title}")
    for name, count in counter.most_common():
        print(f"  {count:>5}  {name!r}")


attempts = failed_connections()
print("=== SSH-Guard-Mini report ===")
print(f"Total failed login attempts: {len(attempts)}")
show("Attacking IPs:", Counter(ip for ip, _ in attempts))
show("Targeted usernames:", Counter(user for _, user in attempts))
print("\nCurrently banned IPs:", ", ".join(banned_ips()) or "none")
