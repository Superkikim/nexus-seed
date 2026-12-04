# Security

## Principles

- **The USB key holds no secret.** It contains the receiver's address and certificate, both public. A lost or copied key is useless without the operator's authenticator.
- **Nothing is reachable before approval.** The firewall is loaded before the network comes up, and blocks all inbound traffic.
- **Approval happens on site.** The operator types a TOTP code on the machine's console. A device elsewhere on the network cannot see or type that code.
- **Least access after approval.** SSH is opened to the controller only, with its key only. No passwords, no root login, no shell on the console.

Details of the firewall rules and accounts are in the [design](design.md#security).

## What it protects against

| Threat | Protection |
|---|---|
| Lost or copied USB key | holds no secret; useless without the authenticator |
| Rogue device on the network sending fake requests | needs a valid code, only visible to the operator |
| Network eavesdropping | requests go over HTTPS, checked against the receiver's certificate |
| Guessing codes | the receiver imposes a delay after 3 failures |
| Access to the seed before approval | no inbound connection is allowed |

## Remaining risks

- **A modified key handed back.** Someone could point it at their own receiver, then capture the machine and the code typed into it. Never use a key that left your hands: create a new one, it takes one command.
- **Someone in the room** may see the code being typed.
- **Hardware details are declared by the machine** (serial numbers, MAC addresses) and can be faked. They are informational, not proof of identity.
- **The official Debian image includes non-free firmware**, kept for hardware support.

## TOTP secrets

Each key has its own TOTP secret, stored by the receiver and the authenticator app only, never on the key. A key can therefore be revoked on its own, by removing its secret from the receiver.
