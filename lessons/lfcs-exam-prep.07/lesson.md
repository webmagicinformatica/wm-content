# User resource limits: ulimit, limits.conf and systemd limits

One user's script starts thousands of processes and the whole server slows to a crawl. A database service crashes with "Too many open files". Both are resource limit problems, and both have a fix that lasts: limits for users at login, and limits for services in systemd. A task may ask for either, so you need to know which mechanism applies where.

## Soft and hard limits

Every process carries a set of limits, inherited from the process that started it. Each limit has two values:

- The **soft** limit is the one enforced right now.
- The **hard** limit is the ceiling. A normal user can raise their soft limit up to the hard limit, and can lower the hard limit, but only root can raise it.

`ulimit` is the shell built-in that shows and sets limits for the current shell and everything it starts:

| Command | Shows |
|---|---|
| `ulimit -a` | all soft limits |
| `ulimit -n` | open files (soft) |
| `ulimit -u` | user processes (soft) |
| `ulimit -Sn` / `ulimit -Hn` | open files, soft / hard |
| `ulimit -Su` / `ulimit -Hu` | processes, soft / hard |

`ulimit -n 1024` changes the current shell only. It is gone when the shell exits, so it never answers a "make it persistent" task.

## limits.conf: persistent limits for users

`/etc/security/limits.conf` and files in `/etc/security/limits.d/` hold the persistent rules. Prefer a new file in `limits.d`, ending in `.conf`, so package updates do not touch it. Each line has four fields:

```text
# domain    type    item      value
alice       hard    nproc     100
@devops     soft    nofile    2048
@devops     hard    nofile    4096
*           soft    core      0
```

- **domain**: a user name, `@group` for every member of a group (primary or supplementary), or `*` for all users. On Debian and Ubuntu, `*` and `@group` lines do not apply to root, so name `root` explicitly if needed; on the RHEL family they do.
- **type**: `soft`, `hard`, or `-` for both.
- **item**: what is limited.
- **value**: a number, or `unlimited`.

The items you meet most:

| Item | Limits |
|---|---|
| `nofile` | open files (file descriptors) |
| `nproc` | processes (and threads) the user can run |
| `maxlogins` | simultaneous logins for the user |
| `core` | size of core dump files, in KB; `0` disables them |
| `fsize` | largest file the user can create, in KB |

`man limits.conf` lists every item.

## pam_limits: when the rules apply

Nothing reads `limits.conf` constantly. The PAM module **pam_limits** applies it when a session starts: a console login, `ssh`, `su`, `sudo -i`. Existing sessions keep their old limits. So to test, start a **new** login:

```bash
su - alice -c 'ulimit -Sn; ulimit -Hn; ulimit -u'
```

If a limit seems to be ignored, check that the login path uses the module: `grep pam_limits /etc/pam.d/*`. On both Ubuntu and the RHEL family, the standard login, ssh and su paths include it.

## Services ignore limits.conf

A systemd service is not a login session. It is started by systemd, not through PAM, so `limits.conf` does nothing for it. Set limits in the unit instead, with a drop-in file:

```bash
sudo systemctl edit nginx
```

In the editor, add:

```ini
[Service]
LimitNOFILE=65536
LimitNPROC=4096
```

`systemctl edit` saves this as `/etc/systemd/system/nginx.service.d/override.conf` and reloads systemd. Then restart and verify:

```bash
sudo systemctl restart nginx
systemctl show nginx -p LimitNOFILE
cat /proc/$(pgrep -o nginx)/limits | grep -i 'open files'
```

`systemctl show` prints `LimitNOFILE=65536`, and `/proc/<pid>/limits` shows the limit the running process really has. A single value sets both soft and hard; `LimitNOFILE=4096:65536` sets them separately. Other directives follow the same pattern: `LimitCORE=`, `LimitFSIZE=`, `LimitAS=`. They are described in `man systemd.exec`. If you write the drop-in file by hand instead, run `systemctl daemon-reload` before the restart.

## Worked example

Task: "Members of group `devops` may run at most 50 processes, and get a soft limit of 2048 open files."

```bash
sudo -i
cat > /etc/security/limits.d/devops.conf <<'EOF'
@devops    hard    nproc     50
@devops    soft    nofile    2048
EOF
su - alice -c 'ulimit -u; ulimit -Sn'
```

The test prints `50` and `2048`. `ulimit -u` shows the soft value, and pam_limits lowers the soft limit to the hard one when the hard limit is lower, so the hard `nproc` of 50 shows up there too. If a value does not show up, check that the file name ends in `.conf`, that `id alice` lists the group, and that the soft value is not above the hard limit, which pam_limits would lower it to.

## Try it

1. On `node1`, as root, create a test user: `useradd -m -s /bin/bash limtest`.
2. Write `limtest  soft  nofile  1500` to `/etc/security/limits.d/limtest.conf`.
3. Run `su - limtest -c 'ulimit -Sn'`. It prints `1500`.
4. Run `ulimit -Sn` in your own shell: it is unchanged, because your session started before the rule.
5. Clean up: `rm /etc/security/limits.d/limtest.conf` and `userdel -r limtest`.

## Exam tips

- Persistent user limits go in `/etc/security/limits.d/<name>.conf`; `ulimit` alone is not persistent.
- Use `@group` for a group, and check the type: `soft`, `hard` or `-`.
- Test with a new login, `su - user -c 'ulimit ...'`, never in your current shell.
- For a service, use `LimitNOFILE=` and friends in a drop-in, restart it, and check `systemctl show` or `/proc/<pid>/limits`.

## Key terms

- **Soft limit**: the limit enforced now; a user can raise it up to the hard limit.
- **Hard limit**: the ceiling; only root can raise it.
- **pam_limits**: the PAM module that applies `limits.conf` when a session starts.
- **Drop-in**: a small file in `<unit>.service.d/` that overrides part of a unit.
