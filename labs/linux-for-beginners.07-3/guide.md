# Lab: Copy a site with rsync and open only the ports you need

**Goal**

You will make a small website on your computer, copy it to `web01` with `scp` and `rsync`, publish it to nginx's folder `/var/www/html`, and then turn on the ufw firewall so that only SSH and HTTP are allowed in.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, and a terminal on your own computer (Terminal on macOS or Linux, PowerShell on Windows).
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Log in to your server with an SSH key** first. `ssh web01 hostname` must print `web01`.
- **rsync:** macOS and most Linux desktops include it (if a Linux system says `rsync: command not found`, install it, for example with `sudo apt install rsync`). **Windows does not include rsync.** Windows users copy the folder with `scp` instead, and do the rsync practice on web01 itself. Each step below says which commands to use.

## Make a site and copy one file with scp

1. On your computer, create a folder with two files.

   macOS or Linux:

   ```bash
   mkdir -p ~/site && cd ~/site
   printf '<!DOCTYPE html>\n<html lang="en">\n<head><meta charset="utf-8"><title>web01</title><link rel="stylesheet" href="style.css"></head>\n<body><h1>Hello from web01</h1><p>Published with rsync.</p></body>\n</html>\n' > index.html
   printf 'body { font-family: sans-serif; max-width: 40em; margin: 2em auto; }\n' > style.css
   ls
   ```

   Windows PowerShell:

   ```powershell
   New-Item -ItemType Directory -Force -Path $HOME\site
   Set-Location $HOME\site
   Set-Content -Path index.html -Value '<!DOCTYPE html>', '<html lang="en">', '<head><meta charset="utf-8"><title>web01</title><link rel="stylesheet" href="style.css"></head>', '<body><h1>Hello from web01</h1><p>Published with rsync.</p></body>', '</html>'
   Set-Content -Path style.css -Value 'body { font-family: sans-serif; max-width: 40em; margin: 2em auto; }'
   Get-ChildItem
   ```

   The folder now lists `index.html` and `style.css`.
2. Copy one file to your home folder on web01 with `scp`, then check that it arrived:

   ```bash
   scp index.html web01:~/
   ssh web01 ls -l index.html
   ```

   `scp` shows a progress line ending in `100%`, and `ls` shows the file on the server. `scp` used your `Host web01` entry for the address, user and key.
3. Remove that test copy: `ssh web01 rm index.html`.

## Copy the whole folder to web01

macOS or Linux: use rsync, with a dry run first.

```bash
cd ~
rsync -avz --dry-run site/ web01:~/site/
```

The list shows `./`, `index.html` and `style.css`, with no `site/` in front of the file names, and the last line ends in `(DRY RUN)`. Nothing was copied. Now run it for real:

```bash
rsync -avz site/ web01:~/site/
```

Run the same command a second time: it lists no files, because nothing changed.

Windows PowerShell: copy the folder with scp.

```powershell
Set-Location $HOME
scp -r site web01:~/
```

Everyone: check the result with `ssh web01 ls site`. It lists `index.html` and `style.css`.

## Publish the site to /var/www/html

1. Log in with `ssh web01`. Keep this session open until the end of the lab.
2. See what the trailing slash changes, with two dry runs. Here you use `-rtv` (recursive, keep times, verbose) instead of `-a`: run as root, `-a` would also copy your user's ownership and permissions onto `/var/www/html` itself.

   ```bash
   sudo rsync -rtv --dry-run ~/site/ /var/www/html/
   sudo rsync -rtv --dry-run ~/site /var/www/html/
   ```

   The first lists `./`, `index.html` and `style.css`. The second lists `site/`, `site/index.html` and `site/style.css`: it would create a folder `/var/www/html/site`, which is not what you want. Both end in `(DRY RUN)`.
3. Publish with the trailing slash:

   ```bash
   sudo rsync -rtv ~/site/ /var/www/html/
   ls -l /var/www/html
   ```

   You see your two files, owned by `root`, next to nginx's default page, `index.nginx-debian.html`. nginx serves `index.html` first, so your page replaces the default one.
4. Check it from the server: `curl http://localhost/` prints your HTML with `Hello from web01`.

## Turn on the firewall

1. In the same `ssh web01` session, check the starting point:

   ```bash
   sudo ufw status
   sudo ufw app list
   ```

   You see `Status: inactive`, and the profiles include `OpenSSH`.

   Multipass also uses SSH for `multipass shell`, so a firewall without an SSH rule would lock you out of both.
2. Allow SSH first, then HTTP, and check the list before you switch anything on:

   ```bash
   sudo ufw allow OpenSSH
   sudo ufw allow 80/tcp
   sudo ufw show added
   ```

   Each `allow` prints `Rules updated` and `Rules updated (v6)`. `show added` lists `ufw allow OpenSSH` and `ufw allow 80/tcp`.
3. Turn the firewall on:

   ```bash
   sudo ufw enable
   ```

   It asks `Command may disrupt existing ssh connections. Proceed with operation (y|n)?`. Type `y` and press Enter. It prints `Firewall is active and enabled on system startup`.
4. Read the result:

   ```bash
   sudo ufw status verbose
   ```

   You see `Status: active`, `Default: deny (incoming), allow (outgoing), disabled (routed)`, and four rules: `22/tcp (OpenSSH)` and `80/tcp`, each also with a `(v6)` version.

## Prove that SSH and the site still work

1. Leave the first session open. On your computer, open a **new** terminal and run:

   ```bash
   ssh web01 hostname
   ```

   It prints `web01`, so new SSH connections still get in.
2. Set the address again in this new terminal (`WEB01=192.168.64.5` on macOS or Linux, `$WEB01 = "192.168.64.5"` in PowerShell, with your own address), then load the site:

   ```bash
   curl "http://$WEB01/"
   ```

   In Windows PowerShell, use `curl.exe`. You see your HTML with `Hello from web01`. You can also open the address in a browser.
3. Optional: see a blocked port. In the web01 session, start a test server on port 8000 with `python3 -m http.server 8000 &`. On your computer, run `curl --max-time 5 "http://$WEB01:8000/"` (or `curl.exe`). It waits and then reports a timeout, because ufw drops the packets. In the web01 session, stop the test server with `kill %1`.
4. Type `exit` to close the first session.

**Check your work**

You are done when:

- `curl "http://$WEB01/"` from your computer shows your page.
- `ssh web01` still logs you in.
- `ssh web01 sudo ufw status` lists only `OpenSSH` and `80/tcp` (plus their `(v6)` versions).

**Clean up**

Keep the firewall on and the site in place: later labs build on this server. The `~/site` folders on your computer and on web01 can stay too. You can stop the server with `multipass stop web01`.
