# Lab: Fix permission denied errors

**Goal**

You will cause a `Permission denied` error on purpose and fix it the right way: read the permission string, change the mode with symbolic `chmod`, change the group with `chgrp`, make a script executable, protect a private key file, and see how `umask` sets the permissions of new files.

**Where and cost**

- **Environment:** your GitHub Codespace (Blank template), in the browser. All the work is in the terminal.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Continue in your Codespace from the previous lab. You need the users `asha` and `ravi` and the group `webteam`. Check with `getent group webteam`: it should end with `asha,ravi`.
- You will switch between three users. The prompt shows who you are; if in doubt, run `whoami`. `sudo su - asha` starts a shell as Asha, and `exit` brings you back to `codespace`. `sudo runuser -u ravi -- command` runs a single command as Ravi. (On an ordinary Ubuntu server you would write `sudo -iu asha` and `sudo -u ravi command`, but your Codespace's sudo rule only allows running commands as root.)

## Cause the error

1. Switch to Asha and create a file in the shared `/tmp` folder. She starts it as a private note, so she makes it readable only by herself:

   ```bash
   sudo su - asha
   echo "Launch plan: new homepage on Friday" > /tmp/plan.txt
   chmod 600 /tmp/plan.txt
   ls -l /tmp/plan.txt
   ```

   `ls -l` shows `-rw------- 1 asha asha`: Asha can read and write, the group `asha` and everyone else get nothing.
2. Go back to `codespace` and try to read the file as Ravi:

   ```bash
   exit
   sudo runuser -u ravi -- cat /tmp/plan.txt
   ```

   You see `cat: /tmp/plan.txt: Permission denied`.

## Read the string and fix it

Asha now wants the team to read the plan. Ravi isn't the owner, so Linux checks the group part, and if he isn't in the file's group, the others part.

1. Switch to Asha again and give the group read access with symbolic `chmod`:

   ```bash
   sudo su - asha
   chmod g+r /tmp/plan.txt
   ls -l /tmp/plan.txt
   ```

   The string is now `-rw-r-----`, but the group is still `asha`. Ravi isn't in the group `asha`, so this alone doesn't help him.
2. Change the file's group to the team. Asha can do this herself, because she is a member of `webteam`:

   ```bash
   chgrp webteam /tmp/plan.txt
   ls -l /tmp/plan.txt
   ```

   You see `-rw-r----- 1 asha webteam`. That is mode `640`: owner read and write, group read, others nothing.
3. Try giving the file to a group she isn't in:

   ```bash
   chgrp ravi /tmp/plan.txt
   ```

   You see `chgrp: changing group of '/tmp/plan.txt': Operation not permitted`. An owner can only choose groups she belongs to.
4. Go back and test as Ravi:

   ```bash
   exit
   sudo runuser -u ravi -- cat /tmp/plan.txt
   ```

   Ravi now reads `Launch plan: new homepage on Friday`.
5. Try it as yourself: `cat /tmp/plan.txt`. You get `Permission denied`, because `codespace` isn't in `webteam` and others have no rights. That is exactly what `640` should do.

## Make a script executable and a key file private

1. As Asha, create a small script in her home folder and try to run it:

   ```bash
   sudo su - asha
   cat > ~/deploy.sh <<'EOF'
   #!/bin/bash
   echo "Deploying the shop site as $(whoami)"
   EOF
   ./deploy.sh
   ```

   You see `-bash: ./deploy.sh: Permission denied`. New files never get `x` automatically.
2. Add execute for the owner only, and run it:

   ```bash
   chmod u+x ~/deploy.sh
   ./deploy.sh
   ```

   It prints `Deploying the shop site as asha`.
3. Make the script private, so only Asha can read or run it. `go=` sets the group and others parts to nothing:

   ```bash
   chmod go= ~/deploy.sh
   ls -l ~/deploy.sh
   ```

   The string is `-rwx------`, mode `700`.
4. Create a stand-in for a private key and lock it down with octal mode:

   ```bash
   echo "not a real key" > ~/demo_key
   chmod 600 ~/demo_key
   stat -c '%a %A %n' /tmp/plan.txt ~/deploy.sh ~/demo_key
   ```

   `stat` prints each file's octal mode, string and name: `640` for the plan, `700` for the script and `600` for the key. SSH refuses private keys that other users can read, so `600` is the mode to remember.

## Check the umask

1. Still as Asha, see her umask and its effect:

   ```bash
   umask
   touch umask-test.txt
   mkdir umask-dir
   ls -ld umask-test.txt umask-dir
   ```

   You see either `0002` or `0022`. With `0002`, the file is `-rw-rw-r--` and the folder `drwxrwxr-x`. With `0022`, the file is `-rw-r--r--` and the folder `drwxr-xr-x`. Either way, nobody gets `x` on a new file.
2. Change the umask for this shell only, and create another file:

   ```bash
   umask 027
   touch private-test.txt
   ls -l private-test.txt
   ```

   The file is `-rw-r-----`: `666` minus the bits in `027` gives `640`.
3. Tidy up the test files and return to `codespace`:

   ```bash
   rm -r umask-test.txt umask-dir private-test.txt
   exit
   ```

   The `umask 027` ends with Asha's shell. Her next shell starts with the default again.

**Check your work**

- `sudo stat -c '%a %n' /tmp/plan.txt /home/asha/deploy.sh /home/asha/demo_key` shows `640`, `700` and `600`. Use `sudo` here: on recent Ubuntu, Asha's home folder is closed to other users.
- `sudo runuser -u asha -- cat /tmp/plan.txt` and `sudo runuser -u ravi -- cat /tmp/plan.txt` both print the plan.

**Clean up**

Keep the users and the group: the next lab uses them. Remove the shared practice file with `sudo rm /tmp/plan.txt`. Asha's `deploy.sh` and `demo_key` go when her account is removed at the end of the next lab. If you are taking a break, stop the Codespace (Command Palette, `Codespaces: Stop Current Codespace`).
