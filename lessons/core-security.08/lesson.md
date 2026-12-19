# Defense in depth: network, host, app and data layers

A developer pushes a small app to a server. The login page has a bug that lets an attacker run a command on the machine. What happens next depends on everything else around that app. If the server can reach the whole internal network, holds a database password in a plain text file and keeps its only backup on the same disk, one bug becomes a full breach. If each of those had its own protection, the same bug might cost an afternoon of clean-up instead. That difference is **defense in depth**.

## The idea

Defense in depth means putting several **independent** layers of protection around what you care about, so that one failure is not the end. Each layer assumes the one in front of it can fail, and does its own job anyway.

Think of a castle. There is a moat, then walls, then guarded doors, and finally a locked treasury. An attacker who crosses the moat still faces the walls. One who gets through a door still cannot open the treasury. No single part has to be perfect.

Two words in that definition matter most:

- **Several**: no single control is ever enough. Firewalls get misconfigured, passwords leak and software has bugs.
- **Independent**: layers should not share a weakness. If the firewall, the server login and the database all use the same admin password, one leaked password opens all three. That is one layer drawn three times, not three layers.

## The layers

A common way to sort controls is by layer, from the outside in.

| Layer | What it protects against | Example controls |
|---|---|---|
| Network | Strangers reaching things they should never touch | Firewalls, private networks, only the ports you need open |
| Host | An attacker taking over or misusing a machine | Patches, least privilege, hardened remote login (SSH), few running services |
| Application | Bad input and misuse of the app's features | Input checks, secrets kept out of code, sign-in and permission checks |
| Data | Theft, tampering and loss of the data itself | Encryption, access control on the data store, backups |

A **control** is any measure that reduces risk: a setting, a tool or a process.

### Network layer

Expose as little as possible. A web server needs its web ports open to the internet; its database does not, so keep the database on a private network that only the app can reach. Close every port you do not need. Allow remote administration only from places you trust.

### Host layer

Each machine protects itself, even if the network lets an attacker in. Install security updates promptly. Give every person and every service only the access it needs, which is the idea of **least privilege**. Allow remote login with keys rather than passwords, and turn off direct administrator login. Remove or stop services you do not use: software that is not running cannot be attacked.

### Application and data layers

The app should check every piece of input instead of trusting it, and should check permissions on every request. Keep secrets such as database passwords and API keys out of the code and out of the repository; load them from a secret store or protected configuration at run time. Encrypt data in transit and at rest, so a stolen disk or captured traffic is unreadable. And keep backups, because the last line of defense for data is being able to get it back.

## Detection and recovery

Prevention eventually fails somewhere, so two more ideas run across every layer:

- **Detection**: logs from the firewall, the servers and the app, collected in one place, with alerts on things that should not happen, such as many failed logins or a large data export.
- **Recovery**: backups that are stored away from the systems they protect, and that you have actually restored in a test. A backup you have never restored is a hope, not a plan.

## Worked example: one attack, stopped at different layers

Take a small web app on a server, with a database behind it. An attacker scans the internet, finds the server and tries a common route: guessing a password for remote login.

| Layer | Control | What happens to the attack |
|---|---|---|
| Network | Remote login allowed only from the office network | Most guesses never reach the server |
| Host | Remote login accepts keys only, and repeat offenders are banned | Guessed passwords are refused outright |
| Application | The app has its own sign-in with multi-factor authentication | A stolen server login does not give app access |
| Data | Database on a private network, with its own credentials; backups encrypted and stored elsewhere | Even with a foothold, the data is hard to reach, and can be restored |
| Detection | Alerts on bursts of failed logins | The team learns about the attempt the same day |

Now suppose the first layer fails, because someone opened remote login to the whole internet while testing. The attack still stops at the host layer. That is the point: every row is a separate chance to stop the attacker, and no single mistake opens everything.

## Try it

1. Pick a system you know, such as a personal website, a team app or a home lab server.
2. Draw four boxes from the outside in: network, host, application, data.
3. In each box, write one control the system already has. Leave a box empty if you cannot name one.
4. Under the boxes, write one detection control and one recovery control.
5. Choose one likely attack, such as a leaked password, and trace it through your boxes. Where is it stopped? Where would it go next if that layer failed?
6. Mark the emptiest box. That is where your next control should go.

## Common mistakes

- Trusting one strong layer, such as a firewall, and leaving everything behind it open.
- Building layers that share a weakness, such as one password or one admin account for everything.
- Treating the private network as safe, so internal services have no logins or checks of their own.
- Keeping backups on the same server or in the same account as the data they protect.
- Collecting logs that nobody reads, with no alert for the events that matter.

## Key terms

- **Defense in depth**: several independent layers of protection, so one failure is not a breach.
- **Control**: a setting, tool or process that reduces risk.
- **Least privilege**: giving each person and service only the access it needs.
- **Layer**: a level of protection, such as network, host, application or data.
- **Detection**: noticing an attack through logs and alerts.
- **Recovery**: getting back to normal, usually from a tested backup.
