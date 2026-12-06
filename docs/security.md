# Security

## Principles

- **The USB key holds no secret.** It contains the key's name and the receiver's address and certificate, all public. A lost or copied key is useless without the operator's authenticator.
- **Nothing is reachable before approval.** The firewall is loaded before the network comes up, and blocks all inbound traffic.
- **Approval happens on site.** The operator types a TOTP code on the machine's console. A device elsewhere on the network cannot see or type that code.
- **Only the controller gets in after approval.** SSH accepts connections from the controller only, with its key only. No passwords, no root login, no shell on the console. The controller then has full control of the machine: its `seed` account has `sudo` without password.
- **A key cannot prove its own integrity.** It is checked from a trusted computer, never by itself.

Details of the firewall rules and accounts are in the [design](design.md#security).

## What it protects against

| Threat | Protection |
|---|---|
| Lost, stolen or copied USB key | holds no secret; useless without the authenticator |
| Machine booted with the key while the operator is away | waits for the code and stays closed |
| Rogue device on the network sending fake requests | needs a valid code, only visible to the operator |
| Fake receiver on the network | the seed checks the receiver's certificate: a fake receiver gets neither the code nor the machine's description, and cannot supply its own SSH key |
| Network access to the seed before approval | no inbound connection is allowed, no service listens |
| Network access to the seed after approval | SSH from the controller only, with its key only |
| Guessing codes | the receiver refuses a key's requests for 60 seconds after 3 failures |
| Probing the receiver | each key reaches it on its own random port, and only works on that port |
| Someone at the machine's keyboard | the console offers the approval prompt only, no shell |
| Controller connecting to the wrong machine | the machine's SSH host key comes with the approval |
| Tampered base image | its signature is verified before use |
| Modified files on a key | detected by [`nexus-seed verify`](#checking-a-key) |

## Remaining risks

| Risk | Consequence | Mitigation |
|---|---|---|
| **A modified key** (lent, left unattended) | It runs any code. Your tool sends it its configuration, possibly secrets, and the typed code can be captured. | Check the key with `nexus-seed verify` before reusing it; when in doubt, discard it and create a new one. A key with tampered firmware can escape the check. |
| **Someone sees the code** being typed | While it is valid, up to one minute after it appears, they can approve their own machine with a copy of the key. | The receiver lists every approval with the machine's description: check that the count matches. |
| **Faked hardware details** (serial numbers, model, MAC addresses) | A machine can pass for another one in the inventory. | Treat them as information, never as proof of identity. |
| **Stolen TOTP secret** (phone or receiver compromised) | The thief can approve any machine with that key. | Protect the receiver; remove the key with `nexus-seed remove`. |
| **Compromised receiver or controller** | Everything: it grants access. | Outside the seed: this is your trusted machine. |
| **Physical access to the machine** | It can be rebooted into another system. | Outside the seed's scope: physical access already gives full control. |

## Checking a key

When a key is created, `nexus-seed` records a SHA-256 checksum of everything written to it, in `local_resources/checksums/`, on the computer that created it. This covers the boot sector and partition table as well as the files.

Before reusing a key that left your hands, plug it into that computer and run:

```sh
./nexus-seed verify
```

It reads the key back and compares it with the checksum. Any change to the content changes the checksum. Booting a machine does not: the seed never writes to its key.

`verify` does not work in WSL, which does not see USB keys: create a new key instead.

Creating a new key is about as quick, and gives the same guarantee. The check tells you more: whether the key was tampered with while out of your sight.

The check is only meaningful from a trusted computer. A modified key could fake a check of its own or send the expected checksum, so the seed neither checks itself at boot nor sends its checksum to the receiver.

Limit: a USB key whose controller firmware was tampered with can show its original content when read and different content at boot. This is a rare and costly attack; the hardware-encrypted key below protects against the more common ones.

## Going further

Beyond what `nexus-seed` does, in order of importance:

1. **Use a hardware-encrypted USB key with a keypad.** The PIN is typed on the key itself. Without it, the key can be neither read nor written, so it cannot be modified while out of your sight. The key unlocks on its own, so any machine can boot from it without a driver. Look for:
   - a keypad on the key: models unlocked by a program on the computer cannot boot;
   - a read-only mode: unlock the key read-only to boot machines, read-write only to create or verify it;
   - automatic locking when unplugged;
   - a lockout after repeated wrong PINs.

   Check that the model boots on your machines before buying several.
2. **Keep the code out of sight.** Shield the keyboard when typing, and check on the receiver that every approval matches a machine you approved.
3. **Protect the [receiver and controller](glossary.md).** They hold the TOTP secrets and the controller's SSH key: encrypt their disks, restrict access, keep them updated.
4. **Remove a lost key at once**, with `nexus-seed remove`: machines booted with it are refused.
5. **Secure Boot with your own keys.** Each machine refuses to boot anything you have not signed, which also stops modified keys. It requires enrolling your keys in the firmware of each machine, and is not supported by `nexus-seed`, which needs Secure Boot [disabled](installation.md#on-site).

## TOTP secrets

Each key has its own TOTP secret, stored by the receiver and the authenticator app only, never on the key. A key can therefore be revoked on its own, with `nexus-seed remove`, which deletes its secret from the receiver.

The secrets stay on the phone. If it is changed, broken or lost, create the keys again, each with a new secret, and remove the old ones with `nexus-seed remove`.
