# Installation

## Supported platforms

To create a key:

| Platform | Supported | Tested |
|---|---|---|
| macOS (Intel or Apple Silicon) with Homebrew | yes | yes |
| Linux with `apt-get`, `dnf`, `pacman` or `zypper` | yes | `apt-get` (Debian) |
| Windows, through WSL 1 ([see below](#windows-wsl)) | yes | yes |
| Windows, in Git Bash, PowerShell or the command prompt | no | |

Machines booted with the seed: x86_64, BIOS or UEFI.

## Getting nexus-seed

```sh
git clone https://github.com/Superkikim/nexus-seed
cd nexus-seed
./nexus-seed --help
```

## Windows (WSL)

On Windows, `nexus-seed` runs in a Debian system provided by WSL 1 (Windows Subsystem for Linux). Debian is the tested choice; any distribution with `apt-get`, `dnf`, `pacman` or `zypper` should work too. It has nothing to do with the seed itself, which is always based on Alpine Linux.

Why WSL 1 rather than WSL 2: WSL 1 needs no hardware virtualization, so it works on any Windows 10 or 11 machine, physical or virtual, x64 or ARM64. WSL 2 brings nothing to `nexus-seed`. If you already use WSL 2, it works as well.

1. Open **PowerShell as administrator** and enable WSL 1:
   ```powershell
   wsl --install --enable-wsl1 --no-distribution
   ```
2. Restart Windows.
3. In **PowerShell as administrator**, install Debian on WSL 1:
   ```powershell
   wsl --set-default-version 1
   wsl --install -d Debian
   ```
4. Debian opens and asks for a user name and a password. They are only used inside WSL.
5. In the Debian window, install Git and get nexus-seed:
   ```sh
   sudo apt update && sudo apt install -y git
   cd ~
   git clone https://github.com/Superkikim/nexus-seed
   cd nexus-seed
   ./nexus-seed --help
   ```

Later, open Debian from the Start menu, or type `wsl` in PowerShell.

Clone into your Debian home folder (`~`), not into a Windows folder such as `/mnt/c/...`: scripts may not run correctly there.

Writing the USB key from WSL is not supported yet.

## Dependencies

`nexus-seed` needs Bash, `curl`, `gpg`, `xorriso` and `qrencode`. `gpg` is provided by the `gnupg` package (`gnupg2` with `dnf`, `gpg2` with `zypper`). On Arch-based systems, `xorriso` is provided by the `libisoburn` package.

You do not have to install them beforehand. When one is missing, `nexus-seed create`:

1. detects the package manager (`brew` on macOS; `apt-get`, `dnf`, `pacman` or `zypper` on Linux);
2. asks a single question, for example:
   ```
   Missing: xorriso qrencode. Install them with apt-get (requires sudo)? [y/N]
   ```
3. if you answer yes, installs them without further questions. `sudo` may still ask for your password.

If you answer no, if the installation fails, or if no supported package manager is found, the script stops and lists the packages to install yourself.

On macOS, Homebrew is not installed for you: see [brew.sh](https://brew.sh). It needs Apple's Command Line Tools, not Xcode.

## Disk space

The Alpine Linux base image, about 400 MB, and the seed's packages, about 7 MB, are downloaded once and kept in `local_resources/cache/`, in the nexus-seed folder. They are replaced when Alpine publishes new versions. Each seed's ISO is written to `local_resources/seeds/`.

`local_resources/` holds everything local to your copy of nexus-seed, and is ignored by Git. You can keep your own files there too, but not in `cache/`: nexus-seed deletes old images from it.

## On site

- Console access to each machine: screen and keyboard, or a BMC virtual console. It is usually needed anyway to choose the USB key at boot.
- An authenticator app supporting TOTP codes.
- A network with DHCP, from which the receiver can be reached. Internet access, if your tool installs packages.

## On the controller

Python 3, for the receiver.
