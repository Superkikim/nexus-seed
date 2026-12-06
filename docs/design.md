# Design

## Purpose

A reusable USB key that boots a bare-metal x86_64 machine into a hardened Alpine Linux live system. The operator approves the machine on site with a code from an authenticator app. A controller then connects over SSH and does everything else with the tool of the user's choice, including any installation to disk.

The seed is never installed and does not touch the disks on its own.

Terms such as seed, receiver and controller are defined in the [glossary](glossary.md).

## Principles

- **The USB key holds no secret.** A lost or copied key is useless without the operator's authenticator. When in doubt about a key, discard it and create a new one.
- **Nothing is reachable before approval.**
- **Tool-agnostic.** Ansible, OpenTofu and Python are the documented examples; only open source tools are used.
- **The operator has console access**: screen and keyboard, or a BMC virtual console. It is needed anyway to choose the USB key at boot on most machines.

## Base image

The official Alpine Linux `standard` image for x86_64 (about 400 MB), checked against its signature. The seed is temporary, so the distribution matters little; Alpine was chosen because it is small, and designed to boot from removable media, run from memory, and load a configuration overlay (`apkovl`) at boot. The seed's additions go into that overlay: the system itself is not rebuilt. The image should include the drivers and firmware of Alpine's standard kernel, so the seed boots on as much hardware as possible; network cards that need firmware are still to be tested (see [below](#still-to-validate)).

Added to the image:

- **The overlay**: the files of the [`seed/`](../seed) folder (approval prompt, firewall, console and service settings), the key's configuration, and the list of services to start. It is packed in a second initramfs, which the boot loader loads from the key with Alpine's, and a boot option tells Alpine to take it from there: an overlay left on a disk of the machine is never used. The key's volume is named `NEXUS_<name>`.
- **The packages the seed installs at boot**, with all their dependencies, from Alpine's repositories: `nftables`, `dhcpcd`, `openssh-server`, `sudo` and `wget`, about 7 MB. They are on the key, so the seed needs no network to install them, and the firewall is in place before the network comes up. Alpine checks them against its signed indexes at boot.

`sudo` is for the `seed` account. Alpine provides `doas` instead, but `sudo` is what most tools expect by default, Ansible included. The `doas-sudo-shim` package, which provides a `sudo` command on top of `doas`, refuses options that Ansible passes by default (`-H`, `-S`).

Apart from `sudo`, nothing is added for the user's tool: it installs what it needs once connected. Ansible, for example, needs Python 3 on the machine, and installs it with its `raw` module (`apk add python3`).

## Creating a key

```sh
./nexus-seed create
```

1. Download the Alpine Linux ISO and verify its signature. It is kept in `local_resources/cache/` for the next keys.
2. Generate the key's unique name: 6 random characters, without the ones easily confused (`0`/`O`, `1`/`I`/`L`), for example `K7MQ2X`. The receiver refuses a name it already knows.
3. Pick the key's receiver port at random, among the free dynamic ports (49152 to 65535).
4. Download the seed's packages and their dependencies, kept in `local_resources/cache/` too, and build the overlay, with a configuration holding the key's name, and the receiver's address, port and certificate. Use `xorriso` to add both to the ISO, with the boot option that loads this overlay.
5. Write the ISO to a USB key chosen and confirmed by the user. Internal disks are refused; external disks are not. Read the key back and compare it with what was written: a failed write is reported at once, not discovered at boot. Record its checksum, so the key can be checked later with `nexus-seed verify` (see [security](security.md#checking-a-key)).
6. Create a TOTP secret for this key, register it with the receiver, and display it once as a QR code and as text, to add to any authenticator app. The screen is cleared once the user confirms it is scanned: the secret is never shown again. The entry is named after the key: `nexus-seed: K7MQ2X`.
7. Start the receiver.

Requirements: Bash, `curl`, `gpg`, `openssl`, `python3`, `qrencode`, `ssh-keygen`, `xorriso`.

Missing dependencies can be installed by the script after a single confirmation: see [installation](installation.md#dependencies).

Each key has its own TOTP secret, so a key can be traced and revoked on its own. The secret is stored by the receiver and the authenticator only, never on the key.

## Receiver

The receiver runs on the computer that creates the keys: `nexus-seed create` starts it, and `nexus-seed receiver` starts it again later. It is a Python program using the standard library only ([`receiver/nexus-seed-receiver`](../receiver/nexus-seed-receiver)). Its data stays in `local_resources/receiver/`: its HTTPS certificate, one file per key with its secret and port, and one file per approved machine.

- Its certificate is created for the computer's address, which is written on each key. Keys only work while the computer keeps that address. Running `create` with another address makes a new certificate: the previous keys then stop working for good.
- It listens on the port of every key, and accepts a key's requests on that port only.
- On approval, it sends the controller's public SSH key to the seed, and records the machine's host key. The controller's key is created once, in `local_resources/controller/`, with an SSH client configuration and the `known_hosts` file.

## Boot sequence

The order matters. If a step fails, the following ones do not run and the machine stays closed.

1. Lock root's password and load the firewall: nothing inbound.
2. Bring up the network (DHCP), outbound only. It never starts if step 1 failed: the console then says so.
3. Tell the receiver that the machine has booted, over HTTPS, checking its certificate. The receiver shows it. If it cannot be reached, the console shows why and what to check, and tries again on request: no code is asked.
4. Show the key's name and ask for the approval code on the console.
5. Send the code and the machine record to the receiver.
6. Rejected: show `REJECTED` and ask again. Approved: show `APPROVED` and the machine's address.
7. Add the controller's public key, received with the approval, and accept SSH connections from the controller only.

The seed itself only needs to reach the receiver. Your tool will usually need Internet access, to install packages: after approval, the seed uses Alpine's online repositories, of the same release, instead of the ones on the key, which only hold the seed's packages.

At any time, the machine's power button shuts the seed down cleanly.

## Approval

The receiver checks the code against the TOTP secret of the key that sent it.

- Each machine needs its own request, with a valid code.
- After 3 failures in a row for a key, the receiver refuses its requests for 60 seconds.
- A code is not single-use: it can approve several machines while it is valid, so an operator does not wait between servers. The previous and next codes are accepted too, for small clock differences: a code stays valid up to one minute after it appears.
- The receiver's clock must be right. The machine's clock only needs to be later than the key's creation, for the receiver's certificate to be accepted; otherwise the console says so.

The [approval request](approval.md) carries a description of the machine and the SSH host key generated at boot, so the controller can verify the machine it connects to.

## Security

Firewall (`nftables`): everything is blocked except what is listed.

| Direction | Before approval | After approval |
|---|---|---|
| Inbound | replies to established connections, required DHCP and ICMP | adds SSH from the controller only |
| Outbound | DHCP, DNS, NTP, and the receiver: its address and the key's port only | adds HTTP and HTTPS, for your tool to install packages |

- A single `seed` account, reachable only with the controller's key. It has full control of the machine, through passwordless `sudo`.
- No passwords and no root login, on the console or over SSH.
- The console offers no shell: only the approval prompt.
- No other listening service.
- The overlay is loaded from the key only, never from a disk of the machine.

## Remaining risks

See [security](security.md#remaining-risks).

## After approval

The seed's job ends when SSH is open. Recommended enrolment, handled by the user's tool: connect with the controller's key, install a key dedicated to this machine, check that the new connection works, and only then remove the first key. A rebooted seed starts over.

Installing to disk is never triggered by the approval alone.

## Still to validate

- Network card support on real hardware: drivers and firmware. Test cards that need firmware and cards that do not. Some drivers work without their firmware, so check the kernel messages (`dmesg`) for a firmware loading error, not only that the network comes up.

## Open questions

- Removing the key right after boot: Alpine runs from memory, but may load drivers and firmware from the key later (`modloop`). Until this is tested, the key stays plugged in until your tool has finished. Copying them to memory at boot would let it move to the next machine right away.
