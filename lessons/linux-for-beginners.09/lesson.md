# Repositories, signing keys and installing a downloaded package

A vendor's install page says: "Add our repository, then run `apt install`." Another tool comes only as a `.deb` file to download. Both are normal, and both give software root access to your server while it installs, so you want to do them the safe way. That means knowing where apt looks for software, how it checks that a package really comes from who it claims, and how to install a downloaded file without breaking dependencies.

## Where apt looks

apt reads its list of repositories, its **sources**, from files in `/etc/apt/`:

| File | Format |
|---|---|
| `/etc/apt/sources.list.d/*.sources` | **deb822**: one field per line. Used by recent Ubuntu releases |
| `/etc/apt/sources.list.d/*.list` | One-line format, one repository per line |
| `/etc/apt/sources.list` | The older main file, one-line format. On recent Ubuntu it holds only a comment pointing to `ubuntu.sources` |

On Ubuntu 24.04 and later, Ubuntu's own repositories are in `/etc/apt/sources.list.d/ubuntu.sources`. A part of it looks like this:

```text
Types: deb
URIs: http://archive.ubuntu.com/ubuntu/
Suites: noble noble-updates noble-backports
Components: main universe restricted multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
```

- **Types**: `deb` for ready-built packages.
- **URIs**: the address of the repository.
- **Suites**: the release and its update channels (`noble` is the code name of Ubuntu 24.04).
- **Components**: the parts of the repository to use.
- **Signed-By**: the key that must have signed this repository.

The same repository in the one-line format is `deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] http://archive.ubuntu.com/ubuntu/ noble main`. You will still see that format in many vendors' instructions; both work.

## Why repositories are signed

Anyone between you and the repository, or anyone who breaks into a mirror, could try to hand you a changed package. To stop that, each repository publishes a signed index. The index lists every package with a checksum, and the signature is made with the repository owner's private key. apt checks the signature with the matching **public key** that you have stored. If the signature is missing or does not match, apt refuses to use that repository and prints an error such as `NO_PUBKEY` or "is not signed".

## Where a modern key goes

- Keys you add yourself go in **`/etc/apt/keyrings/`**, one file per repository. Keys installed by your distribution's packages live in `/usr/share/keyrings/`.
- Each source names its own key with **`Signed-By`** (deb822) or **`signed-by=`** (one-line format). That key is then trusted for that repository only, so a third-party key can never vouch for Ubuntu's own packages.
- The old tool `apt-key` added keys that every repository could use. It is deprecated: Ubuntu 24.04 still has it but prints a warning, and newer releases, such as Debian 13, have removed it. If a guide tells you to run `apt-key add`, look for a newer guide.

## Installing a downloaded .deb

Use apt, and start the file name with `./` so apt knows it is a file and not a package name:

```bash
sudo apt install ./tool_1.2.0_amd64.deb
```

apt reads the file's dependencies and installs them from your repositories. The lower-level `sudo dpkg -i tool_1.2.0_amd64.deb` installs only the file itself. If something it needs is missing, it stops with "dependency problems" and leaves the package half-configured; `sudo apt install -f` (fix broken) then fetches what is missing.

Before installing a file, look inside it. `dpkg -I file.deb` shows its name, version and dependencies, and `dpkg -c file.deb` lists the files it will install.

A downloaded file gets no automatic updates unless it adds a repository for itself, so prefer a repository when the vendor offers one.

On the Red Hat family, the same job is `sudo dnf install ./tool-1.2.0.x86_64.rpm`, which also resolves dependencies. Snap and Flatpak are two other ways to install software: self-contained packages from their own stores, Snap mostly on Ubuntu and Flatpak mostly for desktop apps.

## apt policy: which version, from where?

```bash
$ apt policy tree
tree:
  Installed: 2.1.1-2ubuntu3.24.04.2
  Candidate: 2.1.1-2ubuntu3.24.04.2
  Version table:
 *** 2.1.1-2ubuntu3.24.04.2 500
        500 http://archive.ubuntu.com/ubuntu noble-updates/universe amd64 Packages
        100 /var/lib/dpkg/status
     2.1.1-2ubuntu3 500
        500 http://archive.ubuntu.com/ubuntu noble/universe amd64 Packages
```

- **Installed**: the version you have now, or `(none)`.
- **Candidate**: the version `apt install` or `apt upgrade` would choose.
- **Version table**: every version apt knows, and the repository each comes from. `***` marks the installed one. `500` is the normal priority of a repository; `100 /var/lib/dpkg/status` means "this is what is installed".

Run it after adding a repository to check that the new version really comes from where you expect.

## Worked example: add a vendor's repository

Later, on your web server, you might want a tool from its vendor's own repository. The steps are always the same: store the key, write a source that names it, refresh, and check with `apt policy`. The address and file names below are examples; use the ones from the vendor's official instructions.

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://packages.example.com/apt/key.asc -o /etc/apt/keyrings/example.asc
sudo tee /etc/apt/sources.list.d/example.sources > /dev/null <<'EOF'
Types: deb
URIs: https://packages.example.com/apt
Suites: stable
Components: main
Signed-By: /etc/apt/keyrings/example.asc
EOF
sudo apt update
apt policy example-tool
```

- `install -d` makes sure the keyrings folder exists, and `curl` downloads the vendor's public key into it.
- `tee` writes the deb822 source file; the lines up to `EOF` are its content.
- `apt update` now downloads the vendor's index and checks its signature with that key.
- If the Candidate line of `apt policy` shows a version and the vendor's address appears in the version table, the source and its key work, and `sudo apt install example-tool` is safe to run. If it shows `Candidate: (none)`, read the errors from `apt update`.

## Try it

1. Run `ls /etc/apt/sources.list.d/` and `cat` the `.sources` file you find.
2. Run `apt policy tree` (or any package) and read the Candidate line.
3. Run `ls /etc/apt/keyrings /usr/share/keyrings` to see which keys are stored.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Following an old guide that uses `apt-key add`. Store the key in `/etc/apt/keyrings/` and name it with `signed-by`.
- Running `apt install tool.deb` without `./`. apt then looks for a package with that name.
- Using `dpkg -i` and stopping at the dependency error. Run `sudo apt install -f`, or use `apt install ./file` next time.
- Adding a repository you do not trust. Its packages install with root rights; remove sources you no longer use.

## Key terms

- **Sources**: the list of repositories apt uses, in `/etc/apt/sources.list.d/`.
- **deb822**: the field-per-line format of `.sources` files.
- **Signing key**: the public key apt uses to check that a repository's index is genuine.
- **signed-by**: the option that ties one repository to one key.
- **Candidate**: the version apt would install, as shown by `apt policy`.
