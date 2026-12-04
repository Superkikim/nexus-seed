# Installation

## Supported platforms

To create a key:

| Platform | Supported |
|---|---|
| macOS (Intel or Apple Silicon) with Homebrew | yes |
| Linux with `apt-get`, `dnf`, `pacman` or `zypper` | yes |
| Windows, through WSL ([see below](#windows-wsl)) | to be tested |
| Windows, in Git Bash, PowerShell or the command prompt | no |

Machines booted with the seed: x86_64, BIOS or UEFI.

## Getting nexus-seed

```sh
git clone https://github.com/Superkikim/nexus-seed
cd nexus-seed
./nexus-seed --help
```

## Windows (WSL)

On Windows, `nexus-seed` runs in WSL (Windows Subsystem for Linux), which provides a Debian system inside Windows.

1. Open **PowerShell as administrator** and run:
   ```powershell
   wsl --install -d Debian
   ```
2. Restart Windows when asked.
3. Debian opens and asks for a user name and a password. They are only used inside WSL.
4. In the Debian window, install Git and get nexus-seed:
   ```sh
   sudo apt update && sudo apt install -y git
   cd ~
   git clone https://github.com/Superkikim/nexus-seed
   cd nexus-seed
   ./nexus-seed --help
   ```

Later, open Debian from the Start menu, or type `wsl` in PowerShell.

Clone into your Debian home folder (`~`), not into a Windows folder such as `/mnt/c/...`: scripts may not run correctly there.

If WSL reports that virtualization is not enabled, which happens in most virtual machines, use WSL 1 instead. In PowerShell as administrator:

```powershell
wsl --set-default-version 1
wsl -l -v                       # lists the installed distributions
wsl --set-version Debian 1      # if Debian is listed with version 2
wsl --install -d Debian         # if Debian is not listed
```

Then continue from step 3.

Writing the USB key from WSL is not supported yet.

## Dependencies

`nexus-seed` needs Bash, `curl`, `xorriso` and `qrencode`. On Arch-based systems, `xorriso` is provided by the `libisoburn` package.

You do not have to install them beforehand. When one is missing, `nexus-seed create`:

1. detects the package manager (`brew` on macOS; `apt-get`, `dnf`, `pacman` or `zypper` on Linux);
2. asks a single question, for example:
   ```
   Missing: xorriso qrencode. Install them with apt-get (requires sudo)? [y/N]
   ```
3. if you answer yes, installs them without further questions. `sudo` may still ask for your password.

If you answer no, if the installation fails, or if no supported package manager is found, the script stops and lists the packages to install yourself.

On macOS, Homebrew is not installed for you: see [brew.sh](https://brew.sh). It needs Apple's Command Line Tools, not Xcode.

## On site

- Console access to each machine: screen and keyboard, or a BMC virtual console. It is usually needed anyway to choose the USB key at boot.
- An authenticator app supporting TOTP codes.
- A network with DHCP and Internet access.

## On the controller

Python 3, for the receiver.
