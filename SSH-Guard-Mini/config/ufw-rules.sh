#!/bin/sh
# SSH is allowed BEFORE the firewall is enabled, to avoid lockout
set -e
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw enable
