# Lab: Run nginx as a service and read its logs

**Goal**

You will install the nginx web server on `web01`, control it with `systemctl`, break its configuration on purpose, find the cause with `nginx -t` and `journalctl`, fix it, and make sure nginx starts by itself after a reboot.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, on your computer.
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Create your own Ubuntu server and stop a runaway process** first.
- Continue on `web01` from the previous lab. If you stopped it, start it from your computer's terminal with `multipass start web01`.

## Install nginx and check its status

1. From your computer, open a shell on the server:

   ```bash
   multipass shell web01
   ```

2. Refresh the package lists and install nginx:

   ```bash
   sudo apt update
   sudo apt install -y nginx
   ```

   apt downloads and installs nginx and a few related packages. On Ubuntu, a service is started and enabled as soon as its package is installed.
3. Read its status:

   ```bash
   systemctl status nginx
   ```

   Find these lines. **Loaded** shows the unit file and `enabled; preset: enabled`, so it starts at boot. **Active** says `active (running)` and since when. **Main PID** gives the PID of the nginx master process. The last lines are recent log messages. If the output fills the screen, press `q` to leave it.
4. Ask the web server for its home page headers:

   ```bash
   curl -I http://localhost
   ```

   The first line is `HTTP/1.1 200 OK`, and a `Server: nginx` line follows. The page comes from `/var/www/html`.

## Stop, start, restart and reload

1. Stop it and check:

   ```bash
   sudo systemctl stop nginx
   systemctl is-active nginx
   curl -I http://localhost
   ```

   `is-active` prints `inactive`, and `curl` fails with a message that it couldn't connect to the server on port 80.
2. Start it again and check:

   ```bash
   sudo systemctl start nginx
   systemctl is-active nginx
   ```

   It prints `active`, and `curl -I http://localhost` returns `200 OK` again.
3. Compare restart and reload. Note the **Main PID** in `systemctl status nginx --no-pager`, then run:

   ```bash
   sudo systemctl restart nginx
   systemctl status nginx --no-pager
   ```

   The Main PID has changed, because restart stopped the process and started a new one. Now run `sudo systemctl reload nginx` and check again: the Main PID stays the same, because reload only asked nginx to reread its configuration.

## Break the configuration and read the failure

1. Make a backup copy of the site configuration first. This is a good habit before any edit:

   ```bash
   sudo cp /etc/nginx/sites-available/default /etc/nginx/default.bak
   ```

2. Remove the semicolon from the end of the `server_name _;` line, a classic typo:

   ```bash
   sudo sed -i 's/server_name _;/server_name _/' /etc/nginx/sites-available/default
   ```

3. Test the configuration:

   ```bash
   sudo nginx -t
   ```

   It reports an `[emerg]` error: the `server_name` directive is not terminated by `;`, in `/etc/nginx/sites-enabled/default` with a line number. The last line says the test failed. (`sites-enabled/default` is a link to the file you edited.)
4. See what happens if you restart anyway:

   ```bash
   sudo systemctl restart nginx
   ```

   It fails with `Job for nginx.service failed because the control process exited with error code`, and names two commands to run.
5. Read the status:

   ```bash
   systemctl status nginx --no-pager
   ```

   **Active** now says `failed (Result: exit-code)`. A **Process** line shows that the `ExecStartPre` step, the configuration test that runs before nginx starts, ended with `status=1/FAILURE`. `curl -I http://localhost` can't connect: the site is down.
6. Read the logs for this service only:

   ```bash
   sudo journalctl -u nginx -n 20 --no-pager
   ```

   The newest lines (at the bottom) show the same `[emerg]` message with the file and line, then systemd's `Failed to start` line.
7. Fix the line by putting the semicolon back, test, then restart:

   ```bash
   sudo sed -i 's/server_name _$/server_name _;/' /etc/nginx/sites-available/default
   sudo nginx -t
   sudo systemctl restart nginx
   systemctl is-active nginx
   ```

   `nginx -t` now says the syntax is ok and the test is successful, and `is-active` prints `active`. If the test still fails, copy your backup back with `sudo cp /etc/nginx/default.bak /etc/nginx/sites-available/default` and test again.

## Disable, enable and reboot

1. Turn off start at boot:

   ```bash
   sudo systemctl disable nginx
   systemctl is-enabled nginx
   systemctl is-active nginx
   ```

   `disable` prints a few lines, including one about removing a link under `/etc/systemd/system/multi-user.target.wants/`. `is-enabled` prints `disabled`, but `is-active` still prints `active`: disable doesn't stop a running service.
2. Turn it back on:

   ```bash
   sudo systemctl enable nginx
   systemctl is-enabled nginx
   ```

   `enable` reports that it created the link again, and `is-enabled` prints `enabled`.
3. Prove it with a reboot:

   ```bash
   sudo reboot
   ```

   The shell closes and you are back on your computer. Wait about 30 seconds, then run `multipass shell web01` again.
4. Check that nginx came back by itself, and read its log lines from this boot:

   ```bash
   systemctl is-active nginx
   sudo journalctl -u nginx -b --no-pager
   ```

   It prints `active`, and the journal shows nginx starting during this boot.

**Check your work**

On `web01`:

- `systemctl is-active nginx` prints `active`.
- `systemctl is-enabled nginx` prints `enabled`.
- `curl -I http://localhost` returns `HTTP/1.1 200 OK`.

**Clean up**

Keep nginx installed and running: the later labs use it. You can delete the backup copy with `sudo rm /etc/nginx/default.bak`. Leave the server with `exit`, and stop it with `multipass stop web01` if you want to free your computer's memory.
