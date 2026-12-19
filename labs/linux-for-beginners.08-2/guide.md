# Lab: Make the script safe with checks, loops and functions

**Goal**

You will rebuild `report.sh` so that it stops on errors, checks with a loop that the `nginx` and `ssh` services are running, prints problems to stderr, and exits with code 1 when a check fails. Then you will break nginx on purpose and watch the script catch it.

**Where and cost**

- **Environment:** your Ubuntu server `web01` in Multipass, with nginx installed and serving `/var/www/html`.
- **Time:** about 15 minutes.
- **Cost:** free.

**Before you start**

- Complete **Lab: Write a script that reports on your server** first. You need `~/bin/report.sh`, and `report.sh` must run by name from any folder.
- You will stop nginx for a minute during this lab, so the website on `web01` is briefly down. The last step starts it again.

## Connect and look at exit codes

Continue on `web01` from the previous lab.

1. Connect with `ssh web01` (or `multipass shell web01`) and go to your scripts folder with `cd ~/bin`.
2. See how `systemctl` reports a service's state with an exit code:

   ```bash
   systemctl is-active nginx
   echo $?
   systemctl is-active --quiet nginx
   echo $?
   ```

   The first command prints `active`, and `echo $?` prints `0`, which means success. With `--quiet`, nothing is printed, but the exit code is still `0`. A script only needs the code, so it will use `--quiet`.

## Rewrite the script

1. Open the script with `nano report.sh`, delete everything in it (in nano, hold **Ctrl+K** to cut lines until the file is empty), and paste this version. Save and exit.

   ```bash
   #!/usr/bin/env bash
   # report.sh: print a short report on this server and save a copy.
   # Exits with 1 when a service is not active.
   set -euo pipefail

   outdir="$HOME/reports"
   today=$(date +%F)
   outfile="$outdir/report-$today.txt"

   write_report() {
     local host up disk
     host=$(hostname)
     up=$(uptime -p)
     disk=$(df -h --output=pcent / | tail -n 1 | tr -d ' ')

     echo "Report for $host on $today" > "$outfile"
     echo "Uptime: $up" >> "$outfile"
     echo "Disk used on /: $disk" >> "$outfile"
   }

   check_services() {
     local service
     local failed=0
     for service in nginx ssh; do
       if systemctl is-active --quiet "$service"; then
         echo "OK: $service is active"
       else
         echo "PROBLEM: $service is not active" >&2
         failed=1
       fi
     done
     return "$failed"
   }

   main() {
     if ! mkdir -p "$outdir"; then
       echo "report.sh: cannot create $outdir" >&2
       exit 1
     fi

     write_report
     cat "$outfile"
     echo "Saved to $outfile"

     if ! check_services; then
       echo "report.sh: one or more services need attention" >&2
       exit 1
     fi
   }

   main "$@"
   ```

   What changed:
   - `set -euo pipefail` stops the script on a failed command, an unset variable or a failed pipeline.
   - `main` checks the exit code of `mkdir` itself. If the folder can't be created, it prints a clear message to stderr and exits with 1, instead of failing later with a confusing error.
   - `write_report` holds the report lines from the previous lab. `local` keeps its variables inside the function.
   - `check_services` loops over `nginx` and `ssh`. A healthy service gives an `OK` line on stdout; a stopped one gives a `PROBLEM` line on stderr (`>&2`) and sets `failed=1`. `return "$failed"` hands the result back as the function's exit code.
   - Because `check_services` is the condition of an `if`, a failure there doesn't stop the script early: `main` handles it and exits with 1.
   - The script still runs by name, because it is the same file in `~/bin`.
2. Check the syntax without running anything:

   ```bash
   bash -n report.sh
   ```

   No output means bash found no syntax errors. A typo such as a missing `fi` gives an error with a line number.

## Run it with everything healthy

1. Run the script from any folder and read its exit code:

   ```bash
   cd ~
   report.sh; echo $?
   ```

   You see the three report lines, `Saved to ...`, then `OK: nginx is active`, `OK: ssh is active`, and finally `0`.

   On recent Ubuntu, the SSH service starts when the first connection arrives. You are connected over SSH, so `ssh` is active.

## Break nginx and watch the script catch it

1. Stop nginx:

   ```bash
   sudo systemctl stop nginx
   ```

2. Run the script again:

   ```bash
   report.sh; echo $?
   ```

   The report still prints, followed by `PROBLEM: nginx is not active`, `OK: ssh is active`, `report.sh: one or more services need attention`, and `1`.
3. Prove that the problems go to stderr, by throwing away normal output:

   ```bash
   report.sh > /dev/null; echo $?
   ```

   Only the two error lines and `1` remain. A scheduler or a monitoring tool that saves normal output to a file still sees the errors and the exit code.

## Start nginx again

1. Start nginx and run the script once more:

   ```bash
   sudo systemctl start nginx
   report.sh; echo $?
   ```

   Both services are `OK` again and the last line is `0`.
2. Confirm that the website answers:

   ```bash
   curl -I http://localhost
   ```

   The first line of the reply is `HTTP/1.1 200 OK`.

**Check your work**

You are done when:

- With nginx stopped, `report.sh; echo $?` printed `PROBLEM: nginx is not active` and `1`.
- With nginx running, `report.sh; echo $?` prints `OK` for both services and `0`.
- `head -n 4 ~/bin/report.sh` shows the line `set -euo pipefail`.

**Clean up**

Make sure nginx is running again: `systemctl is-active nginx` must print `active`. If it doesn't, run `sudo systemctl start nginx`. Keep `report.sh`. Leave the server with `exit`, and stop it from your computer with `multipass stop web01` if you are taking a break.
