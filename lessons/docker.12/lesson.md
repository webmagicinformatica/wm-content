# User-defined networks: container DNS and talking by name

Your API container needs to reach a database container. You look up the database's IP address with `docker inspect`, paste it into the API's settings, and it works. Then the database container is replaced, gets a new address, and the API breaks. Containers are meant to be replaced, so hard-coded addresses don't last. What you want is to say "connect to `db`" and let Docker find it. That is what a user-defined network gives you.

## The default bridge has no names

Containers on the **default bridge network** can reach each other by IP address, but not by name:

```bash
docker run -d --name a alpine sleep 300
docker run -d --name b alpine sleep 300
docker exec a ping -c1 b
```

```text
ping: bad address 'b'
```

Years ago the answer was `--link`, which copied names into `/etc/hosts`. It is a legacy feature now. Don't use it in new work.

## Create your own network

A **user-defined bridge network** is a bridge network you create and name yourself. It adds one big feature: **automatic name resolution**.

```bash
docker network create shopnet
docker run -d --name db --network shopnet -e POSTGRES_PASSWORD=example postgres:18
docker run --rm --network shopnet alpine getent hosts db
```

```text
172.18.0.2        db  db
```

Every container on `shopnet` can now reach the database as `db`. When the database container is replaced, the name points to the new address automatically.

Think of it as a team chat where you mention people by name instead of dialling their phone numbers.

## How it works: the embedded DNS server

Docker runs a small **DNS server** (a service that turns names into addresses) for every container on a user-defined network. Inside the container it appears at `127.0.0.11`:

```bash
docker run --rm --network shopnet alpine cat /etc/resolv.conf
```

```text
nameserver 127.0.0.11
```

When a process looks up `db`, the request goes to `127.0.0.11`. Docker answers with the address of the container named `db` on the same network. Names it doesn't know, such as `example.com`, are passed on to the host's normal DNS servers, so internet lookups still work.

A container's name is resolvable only on the networks it is connected to. A container on another network can't see it.

## Aliases: more than one name

Sometimes code expects a different name, such as `database` or `postgres`. Give the container a **network alias**:

```bash
docker run -d --name db --network shopnet --network-alias database \
  -e POSTGRES_PASSWORD=example postgres:18
```

Now both `db` and `database` resolve to the same container on `shopnet`. If several containers share one alias, a lookup returns all of their addresses.

## Several networks: front end and back end

A container can join more than one network. That lets you separate tiers:

| Network | Containers | Why |
|---|---|---|
| `frontnet` | web, api | The web server talks to the API |
| `backnet` | api, db | Only the API talks to the database |

The web container can't resolve or reach `db` at all, because they share no network. If the web server is ever compromised, the database is one step further away.

You can change a running container's networks without restarting it:

```bash
docker network connect backnet api
docker network disconnect frontnet api
```

## Testing from inside

To check that names and ports work, test from a container on the same network, not from the host:

- `getent hosts db` shows what the name resolves to.
- `wget -qO- http://api:8000/health` (in Alpine) or `curl` (in images that have it) shows whether a service answers.
- A throwaway container with `--rm` leaves nothing behind: `docker run --rm --network shopnet alpine getent hosts db`.

## Container ports, not published ports

Between containers on the same network, use the **container port** directly. PostgreSQL listens on 5432 inside its container, so the API connects to `db:5432`. No `-p` is needed for that at all.

Published ports are only for traffic that comes from **outside** Docker, such as your browser. A database that only other containers use should usually not be published. If you publish it as `-p 15432:5432`, other containers still use `db:5432`, never `db:15432`.

## Try it

1. `docker network create shopnet`
2. `docker run -d --name web --network shopnet nginx`
3. `docker run --rm --network shopnet alpine getent hosts web` prints the address.
4. `docker run --rm --network shopnet alpine wget -qO- http://web:80` prints the nginx welcome page.
5. `docker run --rm alpine getent hosts web` on the default bridge prints nothing.
6. Clean up: `docker rm -f web` and `docker network rm shopnet`.

## Common mistakes

- Expecting names to work on the default bridge. Create a network.
- Using the published host port between containers instead of the container port.
- Testing name resolution from the host, where container names don't resolve.
- Putting every container on one network when the database only needs to be reached by the API.
- Hard-coding container IP addresses, which change when containers are replaced.

## Key terms

- **User-defined network**: a network you create with `docker network create`; it resolves container names.
- **Embedded DNS server**: Docker's resolver at `127.0.0.11` inside each container on a user-defined network.
- **Network alias**: an extra name for a container on one network.
- **Container port**: the port the process listens on inside the container; used between containers.
- **Published port**: a host port forwarded into a container; used by traffic from outside.
