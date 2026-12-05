# Design

## Purpose

A reusable USB key that boots a bare-metal x86_64 machine into a hardened Alpine Linux live system. The operator approves the machine on site with a code from an authenticator app. A controller then connects over SSH and does everything else with the tool of the user's choice, including any installation to disk.

The seed is never installed and does not touch the disks on its own.

## Terms

- **Seed**: the live system on the USB key, and the key itself.
- **Receiver**: the HTTPS service that seeds contact at boot. It holds the TOTP secret of each key, checks the code typed by the operator, records the machine's description, and answers with the controller's public SSH key, or a refusal.
- **Controller**: the machine running your tool (Ansible, OpenTofu, a Python script). It holds the private SSH key and connects to the approved machines.

The receiver and the controller are usually the same machine, but do not have to be.

## Principles

- **The USB key holds no secret.** A lost or copied key is useless without the operator's authenticator. When in doubt about a key, discard it and create a new one.
- **Nothing is reachable before approval.**
- **Tool-agnostic.** Ansible, OpenTofu and Python are the documented examples; only open source tools are used.
- **The operator has console access**: screen and keyboard, or a BMC virtual console. It is needed anyway to choose the USB key at boot on most machines.

## Base image

The official Alpine Linux `standard` image for x86_64 (about 400 MB), checked against its signature. The seed is temporary, so the distribution matters little; Alpine was chosen because it is small, and designed to boot from removable media, run from memory, and load a configuration overlay (`apkovl`) at boot. The seed's additions go into that overlay: the system itself is not rebuilt. The image should include the drivers and firmware of Alpine's standard kernel, so the seed boots on as much hardware as possible; this is still to be confirmed on real hardware (see [below](#to-validate-with-a-prototype)).

Added to the image, from Alpine's signed repository:

- the seed's scripts and the key's configuration;
- `nftables` and its dependencies. They must be on the key, because the firewall is loaded before the network comes up;
- `sudo`, for the `seed` account. Alpine provides `doas` instead, but `sudo` is what most tools expect by default, Ansible included. The `doas-sudo-shim` package, which provides a `sudo` command on top of `doas`, refuses options that Ansible passes by default (`-H`, `-S`). It is on the key so the seed only ever needs to reach the receiver.

Everything else the seed needs is already in the image: `openssh-server`, `dhcpcd`, `wget`.

Apart from `sudo`, nothing is added for the user's tool: it installs what it needs once connected. Ansible, for example, needs Python 3 on the machine, and installs it with its `raw` module (`apk add python3`).

## Creating a key

```sh
./nexus-seed create --name rack-a --receiver 192.168.1.10
```

1. Download the Alpine Linux ISO and verify its signature. It is kept in `cache/` for the next keys.
2. Use `xorriso` to add the overlay: the boot scripts, the `nftables` and `sudo` packages, and a configuration holding the key's name and ID and the receiver's address and certificate.
3. Create a TOTP secret for this key, register it with the receiver, and display it as a QR code and as text, to add to any authenticator app.
4. Write the ISO to a USB key chosen and confirmed by the user. Internal disks are refused.
5. Record a checksum of everything written, so the key can be checked later with `nexus-seed verify`: see [security](security.md#checking-a-key).

Requirements: Bash, `curl`, `gpg`, `xorriso`, `qrencode`.

Missing dependencies can be installed by the script after a single confirmation: see [installation](installation.md#dependencies).

Each key has its own TOTP secret, so a key can be traced and revoked on its own. The secret is stored by the receiver and the authenticator only, never on the key. Keys are simplest to create on the receiver's machine; otherwise the secret must be copied to the receiver.

## Boot sequence

The order matters. If a step fails, the following ones do not run and the machine stays closed.

1. Load the firewall: nothing inbound.
2. Bring up the network (DHCP), outbound only.
3. Show the key's name and ask for the approval code on the console.
4. Send the code and the machine record to the receiver over HTTPS, checking its certificate.
5. Rejected: show `REJECTED` and ask again. Approved: show `APPROVED` and the machine's address.
6. Add the controller's public key, received with the approval, and open SSH to the controller only.

The seed itself only needs to reach the receiver. Your tool will usually need Internet access, to install packages.

## Approval

The receiver checks the code against the TOTP secret of the key that sent it.

- A code only approves the request that carried it.
- After 3 failures, the receiver imposes a delay.
- The current code can approve several machines within its 30-second window, so an operator does not wait between servers.
- The receiver's clock must be right; the seed's clock does not matter.

The [approval request](approval.md) carries a description of the machine and the SSH host key generated at boot, so the controller can verify the machine it connects to.

## Security

Firewall (`nftables`): everything is blocked except what is listed.

| Direction | Before approval | After approval |
|---|---|---|
| Inbound | replies to established connections, required DHCP and ICMP | adds SSH from the controller only |
| Outbound | DHCP, DNS, NTP, HTTPS to the receiver | adds HTTP and HTTPS, for your tool to install packages |

- A single `seed` account with passwordless `sudo`, reachable only with the controller's key.
- No passwords and no root login, on the console or over SSH.
- The console offers no shell: only the approval prompt.
- No other listening service.

## Remaining risks

See [security](security.md#remaining-risks).

## After approval

The seed's job ends when SSH is open. Recommended enrolment, handled by the user's tool: connect with the controller's key, install a key dedicated to this machine, check that the new connection works, and only then remove the first key. A rebooted seed starts over.

Installing to disk is never triggered by the approval alone.

## Outside the seed

Handled on installed systems, not by the seed: a rescue access for when the controller is unavailable. Offer two options, SSH key with TOTP, or a FIDO2 hardware key.

## To validate with a prototype

- Loading the overlay added to the ISO at boot.
- Installing `nftables` from the key and loading the firewall before the network comes up.
- Replacing the console login with the approval prompt.
- Checking the receiver's certificate with the `wget` included in the image.
- Network card support on real hardware: drivers and firmware. Test a card that needs firmware (Realtek RTL8125: `r8169` driver, `rtl_nic` firmware) and one that does not (Intel I211). A Realtek card may work without its firmware, so check the kernel messages (`dmesg`) for a firmware loading error, not only that the network comes up.
- Booting the modified ISO in both BIOS and UEFI.

## Open questions

- Removing the key right after boot: Alpine runs from memory, but may load drivers and firmware from the key later (`modloop`). Copying them to memory at boot would let the key move to the next machine right away.
