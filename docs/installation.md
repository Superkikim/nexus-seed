# Installation

## Supported platforms

To create a key:

| Platform | Supported | Tested |
|---|---|---|
| macOS (Intel or Apple Silicon) with Homebrew | yes | yes |
| Linux with `apt-get`, `dnf`, `pacman` or `zypper` | yes | `apt-get` (Debian), `pacman` (Manjaro) |
| Windows, through WSL ([see below](#windows-wsl)) | yes | partly: creating a key, not approving a machine |
| Windows, in Git Bash, PowerShell or the command prompt | no | |

Machines booted with the seed: x86_64, BIOS or UEFI. Tested on a physical machine (UEFI) and in a virtual machine (BIOS and UEFI).

## Getting nexus-seed

```sh
git clone https://github.com/Superkikim/nexus-seed
cd nexus-seed
./nexus-seed --help
```

## Windows (WSL)

On Windows, run `nexus-seed` in [WSL](https://learn.microsoft.com/windows/wsl/install), as on Linux.

Clone it into your Linux home folder (`~`), not into a Windows folder such as `/mnt/c/...`: scripts may not run correctly there.

WSL does not see the USB keys plugged into Windows, so `nexus-seed` cannot write or check them from WSL. It builds the seed's ISO, shows its path as seen from Windows, and waits while you write it to the key with a Windows tool such as [balenaEtcher](https://etcher.balena.io) or [Rufus](https://rufus.ie) (in DD mode).

By default, machines cannot reach a receiver running in WSL 2, which is behind its own network address translation. It should work as follows, but this has not been tested yet:

1. Use WSL's [mirrored networking mode](https://learn.microsoft.com/windows/wsl/networking#mirrored-mode-networking), which requires Windows 11 22H2 or later.
2. Allow inbound connections in the Hyper-V firewall, as described on the same page, for the [receiver's ports](#on-site).

Do this before creating keys: they hold the receiver's address.

## Dependencies

`nexus-seed` needs Bash, `curl`, `gpg`, `openssl`, `python3` (for the receiver, standard library only), `qrencode`, `ssh-keygen` and `xorriso`. `gpg` is provided by the `gnupg` package (`gnupg2` with `dnf`, `gpg2` with `zypper`), `ssh-keygen` by the OpenSSH client (`openssh-client` with `apt-get`, `openssh-clients` with `dnf` and `zypper`, `openssh` otherwise; included in macOS). On Arch-based systems, `python3` is provided by the `python` package and `xorriso` by `libisoburn`.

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

The Alpine Linux base image, about 400 MB, and the seed's packages, about 7 MB, are downloaded once and kept in `local_resources/cache/`, in the nexus-seed folder. They are replaced when Alpine publishes new versions.
`local_resources/` holds everything local to your copy of nexus-seed, and is ignored by Git. `--data-dir` uses [another folder](usage.md#data-folder) instead. You can keep your own files there too, but not in `cache/`: nexus-seed deletes old images from it.

## On site

- Console access to each machine: screen and keyboard, or a BMC virtual console. It is usually needed anyway to choose the USB key at boot.
- Secure Boot disabled on each machine, in its firmware setup: it refuses to boot the seed. You can enable it again afterwards, if the system you install supports it.
- An authenticator app supporting TOTP codes.
- A network with DHCP, from which the computer that created the keys can be reached: it runs the receiver. Internet access, if your tool installs packages.
- On the computer that runs the receiver, a firewall that accepts inbound TCP connections on ports 49152 to 65535, or only on your keys' ports, which the receiver shows when it starts. It must also be able to reach the machines over SSH (port 22). For WSL, [see above](#windows-wsl).
