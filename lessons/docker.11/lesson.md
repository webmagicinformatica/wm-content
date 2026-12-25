# Docker networking: bridge, host and none, and publishing ports

You start a web server in a container, open `http://localhost:8080` in your browser, and nothing answers. The container is running and its logs look healthy. The missing piece is almost always the network: the container lives on its own private network, and nothing outside can reach it until you open a door. This page explains where containers sit on the network, how published ports work, and which network driver to choose.

## Every container gets its own network

When Docker starts a container, it gives it its own **network namespace**: a private copy of the network stack with its own interfaces, IP addresses, routing table and ports. That is why two containers can both listen on port 80 without a clash. Each one has its own port 80.

By default, a new container joins the **default bridge network**. On a Linux host this is a virtual switch called `docker0`. Docker connects each container to it with a virtual cable (a veth pair) and gives the container a private IP address, usually from the `172.17.0.0/16` range.

Think of the bridge as an office switchboard. Inside lines can call each other freely, but a call from outside the building only gets through to an extension that has been published.

## Publishing a port

Without `-p`, a container on a bridge network can't be reached from outside the host. Publishing a port tells Docker to forward traffic from a port on the host to a port in the container:

```bash
docker run -d --name web -p 8080:80 nginx
```

The order is always **host:container**. Traffic arriving at the host on port 8080 is forwarded to port 80 inside the container. You can check the mapping with:

```bash
docker port web
```

```text
80/tcp -> 0.0.0.0:8080
80/tcp -> [::]:8080
```

Traffic in the other direction works without any setup. When a container opens a connection to the internet, Docker uses **NAT** (network address translation): the packets leave with the host's address, and replies find their way back to the container.

## Bind to 127.0.0.1 when only you need it

Look at the `0.0.0.0` in that output. By default, `-p 8080:80` listens on **every** address of the host, so anyone who can reach the host's network can reach the container. On a laptop on public Wi-Fi, or a server with a public IP, that may be far more than you wanted. Docker's port rules can also bypass a host firewall such as `ufw`, so don't rely on one to hide a published port.

When only the host itself needs access, bind the port to the loopback address:

```bash
docker run -d --name admin -p 127.0.0.1:8081:80 nginx
```

Now the page opens from the host, and nothing else on the network can reach it.

## The three built-in networks

`docker network ls` shows the networks Docker creates for you:

```text
NETWORK ID     NAME      DRIVER    SCOPE
910497771a72   bridge    bridge    local
4cb4779c5cdd   host      host      local
502a2f78a829   none      null      local
```

| Network | What the container gets | Use it for |
|---|---|---|
| `bridge` (the default) | Its own namespace, a private IP, NAT out, published ports in | Almost everything |
| `host` | The host's own network stack: no isolation, no port mapping | Tools that need the host's interfaces, or very high network throughput, on Linux |
| `none` | Only a loopback interface, no network at all | Batch jobs that must not talk to anything |

With `--network host`, a server listening on port 80 in the container is listening on port 80 of the host. There is nothing to publish, and `-p` is ignored. You lose isolation, and port clashes with the host become your problem. Host networking is a Linux feature; on Docker Desktop it behaves differently, so check the documentation before relying on it there.

With `--network none`, the container can only reach itself. That is useful when a job processes files and should never call out.

## Other drivers in one line each

- **overlay**: one network across several Docker hosts, used by Docker Swarm.
- **macvlan**: gives a container its own MAC address so it looks like a physical machine on your LAN.
- **ipvlan**: like macvlan, but containers share the host's MAC address.

Most people never need these on a single host.

## Looking at a network

`docker network inspect bridge` prints JSON with the subnet, the gateway and every connected container with its IP address. To get just one value:

```bash
docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' web
```

```text
172.17.0.2
```

That private IP is reachable from the host and from other containers on the same bridge, but not from your browser on another machine. For that, you publish a port.

## Try it

1. Run `docker run -d --name web -p 8080:80 nginx` and open `http://localhost:8080`. You see the nginx welcome page.
2. Run `docker port web` and read the host address and port.
3. Run `docker run -d --name local-only -p 127.0.0.1:8081:80 nginx` and check `docker port local-only`: it shows `127.0.0.1:8081`.
4. Run `docker run --rm --network none alpine ip addr` and see that only `lo`, the loopback interface, exists.
5. Clean up: `docker rm -f web local-only`.

## Common mistakes

- Writing the port pair backwards. It is `-p host:container`, so `-p 80:8080` sends host port 80 to container port 8080.
- Forgetting `-p` and expecting the container's private IP to work from another machine.
- Publishing a database port on all addresses when only the host's own tools need it. Use `127.0.0.1:` in front.
- Using `--network host` and also passing `-p`. With host networking, the published port is ignored.
- Expecting `EXPOSE` in a Dockerfile to publish a port. It only documents one.

## Key terms

- **Network namespace**: a private copy of the network stack for one container.
- **Bridge network**: a virtual switch on the host; the default network for containers.
- **docker0**: the Linux interface behind the default bridge network.
- **Publishing a port**: forwarding a host port to a container port with `-p host:container`.
- **NAT**: rewriting addresses so containers can reach outside networks through the host.
- **Host network**: the container uses the host's network stack directly, with no isolation.
- **None network**: the container has no network apart from loopback.
