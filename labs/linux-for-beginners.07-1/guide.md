# Lab: Trace a broken connection to your web server

**Goal**

You will collect `web01`'s network facts (address, gateway, DNS server and listening ports), test the website from your own computer, then stop nginx on purpose and use the troubleshooting ladder to see exactly which check fails.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, and a terminal on your own computer (Terminal on macOS or Linux, PowerShell on Windows).
- **Time:** about 15 minutes.
- **Cost:** free. Multipass runs on your own computer.

**Before you start**

- Complete **Lab: Run nginx as a service and read its logs** first. `web01` must exist and nginx must be installed.
- Run `multipass list` on your computer. If `web01` shows `Stopped`, start it with `multipass start web01`.
- In this lab, "on web01" means in a shell opened with `multipass shell web01`, and "on your computer" means in a normal terminal on your own machine. Keep one of each open.

## Collect web01's network facts

1. On your computer, show the server's details:

   ```bash
   multipass info web01
   ```

   Find the `IPv4` line, for example `192.168.64.5`. Your address will be different; write it down.
2. Open a shell on the server with `multipass shell web01`. The prompt changes to `ubuntu@web01:~$`.
3. On web01, list the interfaces and addresses:

   ```bash
   ip -br a
   ```

   You see `lo` with `127.0.0.1/8`, and one more interface (often `ens3`, `enp0s1` or `eth0`) that is `UP` and shows the same IPv4 address as `multipass info`, followed by `/24` or similar.
4. Find the default gateway:

   ```bash
   ip r
   ```

   The first line starts with `default via` and an address. That is the gateway.
5. Find the DNS server:

   ```bash
   resolvectl status
   ```

   Look for `DNS Servers:` under your interface. With Multipass it is often the same address as the gateway. Press `q` if the output opens in a pager.
6. Start your notes file with the address and the gateway:

   ```bash
   echo "web01 network facts" > ~/net.txt
   ip -br a >> ~/net.txt
   ip r | grep default >> ~/net.txt
   ```

   These commands print nothing.

## Find nginx in the listening ports

1. On web01, list the listening TCP ports with their programs:

   ```bash
   sudo ss -tlnp
   ```

   Find these lines:
   - `0.0.0.0:80` and `[::]:80` with `nginx`: the web server listens on every address, so other machines can reach it.
   - `0.0.0.0:22` and `[::]:22` with `sshd` or `systemd`: SSH, which Multipass itself uses for `multipass shell`.
   - `127.0.0.53%lo:53` and `127.0.0.54:53` with `systemd-resolve`: the local DNS stub, reachable only from web01 itself.
2. Add the nginx lines to your notes:

   ```bash
   sudo ss -tlnp | grep nginx >> ~/net.txt
   ```

## Test from your computer

1. On your computer, store the address in a variable so the next commands work as written. Use your own address from `multipass info web01`.

   macOS or Linux:

   ```bash
   WEB01=192.168.64.5
   ```

   Windows PowerShell:

   ```powershell
   $WEB01 = "192.168.64.5"
   ```

2. Check that the server is reachable. On macOS or Linux:

   ```bash
   ping -c 3 $WEB01
   ```

   On Windows, use `ping -n 3 $WEB01`. You should see three replies with times in milliseconds and `0% packet loss` (Windows says `Lost = 0`).
3. Ask the web server for its headers:

   ```bash
   curl -I "http://$WEB01"
   ```

   In Windows PowerShell, type `curl.exe` instead of `curl` (plain `curl` there is a different PowerShell command). The first line is `HTTP/1.1 200 OK`, and a `Server: nginx` line follows. Every rung of the ladder works.

## Break it and find the failing check

1. On web01, stop the web server:

   ```bash
   sudo systemctl stop nginx
   ```

2. On your computer, walk the ladder again. Run the same `ping` command: the replies still come back, so the machine is reachable.
3. Run the same `curl -I` command. It fails at once with an error such as `curl: (7) Failed to connect to 192.168.64.5 port 80 after 2 ms: Couldn't connect to server` (the exact wording differs between curl versions). A fast refusal means the machine answered but nothing is listening on port 80.
4. On web01, confirm it:

   ```bash
   sudo ss -tlnp | grep ':80 '
   ```

   This prints nothing: no program listens on port 80.
5. Start nginx again and check it:

   ```bash
   sudo systemctl start nginx
   sudo ss -tlnp | grep ':80 '
   ```

   The two nginx lines are back.
6. On your computer, run the `curl -I` command once more. It returns `HTTP/1.1 200 OK` again.

**Check your work**

You are done when:

- `curl -I "http://$WEB01"` from your computer (with `curl.exe` in Windows PowerShell) returns `HTTP/1.1 200 OK`.
- `cat ~/net.txt` on web01 shows the server's address (the `ip -br a` lines), the `default via` gateway line and the nginx lines with port `80`.

**Clean up**

Nothing to clean up. Keep `~/net.txt` and keep nginx running. Type `exit` to leave the web01 shell. You can leave `web01` running for the next lab, or stop it with `multipass stop web01` and start it again later.
