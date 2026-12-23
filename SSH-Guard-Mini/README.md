# SSH-Guard-Mini

SSH hardening lab on Ubuntu Server 24.04: key-only login, UFW, fail2ban and a small log report (Python standard library only).

## Layout
| Path | Purpose |
|---|---|
| `config/00-ssh-guard.conf` | goes to `/etc/ssh/sshd_config.d/` |
| `config/ufw-rules.sh` | firewall rules |
| `config/jail.local` | goes to `/etc/fail2ban/` |
| `scripts/ssh_report.py` | failed-login report |
| `docs/` | ban/unban test and sample report |

## Setup
Keep your current session open until each test passes. Take a VM snapshot first.

1. Create a key on your machine and add the `.pub` line to `~/.ssh/authorized_keys` on the server. **Test key login in a second session.**
       ssh-keygen -t ed25519 -f ~/.ssh/guard_ed25519
2. Back up, then harden SSH:
       sudo cp -a /etc/ssh /etc/ssh.bak
       sudo cp config/00-ssh-guard.conf /etc/ssh/sshd_config.d/
       sudo sshd -t && sudo systemctl reload ssh
3. Firewall:
       sudo cp -a /etc/ufw /etc/ufw.bak
       sudo cp -a /etc/default/ufw /etc/default/ufw.bak
       sh config/ufw-rules.sh
4. fail2ban (edit `ignoreip` first):
       sudo apt update && sudo apt install -y fail2ban
       sudo cp -a /etc/fail2ban /etc/fail2ban.bak
       sudo cp config/jail.local /etc/fail2ban/
       sudo fail2ban-client -t && sudo systemctl enable fail2ban && sudo systemctl restart fail2ban

## fail2ban settings
- `maxretry = 3`: failures allowed before a ban.
- `findtime = 10m`: window in which those failures are counted.
- `bantime = 10m`: how long the ban lasts.

## Verification
    sudo sshd -T | grep -E '^(pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin)'
    sudo ufw status verbose
    sudo fail2ban-client status sshd
    sudo python3 scripts/ssh_report.py

Test brute-force blocking only from your own VM against your own server (see `docs/ban-unban-test.md`).

## Limitations
- Lab setup: Multipass uses NAT, so the network is not fully isolated.
- Addresses in `ignoreip` are never banned.
- Bans are temporary and do not stop slow or widely distributed attacks.
- SSH is open from any source; restrict it by address where possible.
- The report counts failed connections, not every password or key tried, so it can differ from fail2ban's counter.
- The report only sees what journald still keeps and depends on OpenSSH message formats.
