# Ban / unban test

Lab: `guard` = 10.186.170.245, `attacker` = 10.186.170.210 (excerpts from the real run).

## Banned
    $ sudo fail2ban-client status sshd
       |- Currently banned: 1
       |- Total banned:     1
       `- Banned IP list:   10.186.170.210
    $ sudo ufw status numbered
    [ 1] Anywhere   REJECT IN   10.186.170.210   # by Fail2Ban after 3 attempts against sshd

    attacker$ ssh ubuntu@10.186.170.245
    ssh: connect to host 10.186.170.245 port 22: Connection refused

## Unbanned
    $ sudo fail2ban-client set sshd unbanip 10.186.170.210
    1
    $ sudo fail2ban-client status sshd
       |- Currently banned: 0
       `- Banned IP list:
    (the REJECT rule is gone from UFW)

    attacker$ ssh ubuntu@10.186.170.245
    ubuntu@10.186.170.245: Permission denied (publickey).
