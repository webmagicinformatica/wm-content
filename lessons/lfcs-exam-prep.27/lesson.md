# Reverse proxies and load balancers with nginx and HAProxy

Two web servers each serve the same site, and a task says: "Users must reach the site through one address on node1, port 8000, and the requests must be shared between both servers." That is a load balancer. The exam objective calls it "implement reverse proxies and load balancers", and the usual tools are nginx and HAProxy.

## Reverse proxy and load balancer

A **reverse proxy** accepts requests from clients and passes them to a server behind it, then returns the answer. The client only ever talks to the proxy. A **load balancer** is a reverse proxy with more than one server behind it, called **backends** or **upstreams**, that spreads requests across them.

Why put one in front:

- **One public address** for many servers, which can change without clients noticing.
- **TLS in one place**: the certificate lives on the proxy, and the backends can speak plain HTTP on a private network.
- **Spreading load** and **surviving a failure**: if one backend stops answering, the others take the traffic.

## nginx as a reverse proxy

The simplest proxy is one `location` block with `proxy_pass`:

```nginx
server {
    listen 8000;
    location / {
        proxy_pass http://10.99.0.2:8081;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

`proxy_set_header Host $host` passes on the name the client asked for, so a backend that serves several sites picks the right one. `X-Forwarded-For` tells the backend the client's real address, which it would otherwise not see.

Where the file goes depends on the distribution:

| System | Site files |
|---|---|
| Ubuntu | `/etc/nginx/sites-available/NAME`, enabled with a symlink in `/etc/nginx/sites-enabled/` |
| RHEL family | `/etc/nginx/conf.d/NAME.conf` |

## nginx upstream blocks: load balancing

An `upstream` block names a group of servers. `proxy_pass` then points to the group's name:

```nginx
upstream web_pool {
    zone web_pool 64k;
    server 127.0.0.1:80;
    server node2:8081 weight=2 max_fails=3 fail_timeout=30s;
    server 10.99.0.3:80 backup;
}

server {
    listen 8000;
    location / {
        proxy_pass http://web_pool;
        proxy_set_header Host $host;
    }
}
```

What each option does:

- **Round robin** is the default: requests go to each server in turn.
- `least_conn;` at the top of the block sends each request to the server with the fewest active connections instead.
- `weight=2` gives a server twice the share of requests.
- `max_fails=3 fail_timeout=30s`: after three failed attempts within 30 seconds, nginx stops using that server for 30 seconds.
- `backup` marks a server that only receives traffic when all the others are unavailable.
- `zone` keeps the group's state in shared memory, so all nginx worker processes follow the same rotation.

## HAProxy in brief

HAProxy is a dedicated load balancer with one configuration file, `/etc/haproxy/haproxy.cfg`. A **frontend** is where clients connect, and a **backend** is the group of servers:

```text
frontend web
    bind *:8000
    default_backend app

backend app
    balance roundrobin
    server node1 127.0.0.1:80 check
    server node2 node2:8081 check
```

`check` turns on active health checks: HAProxy tests each server regularly and skips the ones that fail. Other `balance` methods include `leastconn` and `source`. Test the file with `haproxy -c -f /etc/haproxy/haproxy.cfg`, then `sudo systemctl reload haproxy`. Install it with `apt install haproxy` or `dnf install haproxy`.

## Testing and logs

```bash
sudo nginx -t                    # syntax check; must say "test is successful"
sudo systemctl reload nginx
for i in 1 2 3 4; do curl -s http://node1:8000; done
```

If each backend's page prints its own host name, the loop shows them in turn. When a request fails, read `/var/log/nginx/error.log`: "connect() failed (111: Connection refused)" means the backend is not listening or a firewall rejected the connection, and "(13: Permission denied)" on the RHEL family usually means SELinux.

## SELinux on the RHEL family

By default SELinux does not let the web server process open network connections to other servers, so a proxy gets "502 Bad Gateway". Allow it persistently with a boolean:

```bash
sudo setsebool -P httpd_can_network_connect 1
```

If nginx must listen on a port that SELinux does not label as a web port, add it with `semanage port -a -t http_port_t -p tcp PORT`, as for any service on a new port. Open the listening port in firewalld too.

## Worked example

On node1, nginx serves its own page on port 80, and node2 serves its page on port 8081. Save the `upstream` and `server` blocks above (without the backup line) as `/etc/nginx/sites-available/lb`, then:

```bash
sudo ln -s /etc/nginx/sites-available/lb /etc/nginx/sites-enabled/lb
sudo nginx -t
sudo systemctl reload nginx
for i in 1 2 3 4; do curl -s http://node1:8000; done
```

With equal weights the answers alternate between node1 and node2. With `weight=2` on node2, node2 answers twice as often.

## Try it

1. On a test server with nginx, start two small backends: `python3 -m http.server 9001` and `python3 -m http.server 9002`, each in its own folder with a different `index.html`.
2. Write an `upstream` block with both ports and a `server` block on port 8000.
3. Run `nginx -t`, reload, and curl port 8000 four times.
4. Stop one backend and curl again: nginx skips it after the failure.
5. Clean up: remove the site file, reload nginx, and stop the backends.

## Exam tips

- Run `nginx -t` or `haproxy -c -f` before every reload, and enable the service so it starts at boot.
- Verify like the grader: curl the proxy several times and see more than one backend answer.
- On the RHEL family, a 502 from a proxy is often SELinux: `setsebool -P httpd_can_network_connect 1`.
- Remember the firewall on both the proxy port and the backend ports.
- Examples are in `/usr/share/doc/nginx*`, `/usr/share/doc/haproxy*` and the configuration files the packages install.

## Key terms

- **Reverse proxy**: a server that receives client requests and forwards them to servers behind it.
- **Load balancer**: a reverse proxy that spreads requests over several backends.
- **Upstream / backend**: the group of servers behind a proxy.
- **Round robin**: sending requests to each backend in turn.
- **Health check**: a test that decides whether a backend receives traffic.
