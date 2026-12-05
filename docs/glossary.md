# Glossary

- **Approval**: the operator's go-ahead for one machine, given by typing a code on its console. Until a machine is approved, nothing can reach it. See the [design](design.md#approval).
- **Authenticator app**: a phone app that shows TOTP codes for any service, from a QR code or an `otpauth://` link. Each key appears in it as a separate entry. Open source apps without an account or cloud sync keep the secrets on the phone only, for example [Aegis](https://github.com/beemdevelopment/Aegis) (Android) or [2FAS](https://github.com/twofas) (Android, iOS).
- **Base image**: the official Alpine Linux image the seed is built from, downloaded and checked against its signature by `nexus-seed create`. See the [design](design.md#base-image).
- **Controller**: the machine running your tool (Ansible, OpenTofu, a Python script). It holds the private SSH key and connects to the approved machines. Often the same machine as the receiver.
- **Key**: the USB key holding a seed. Each key has a unique name, generated when it is created (for example `K7MQ2X`), and its own TOTP secret. The name identifies the key everywhere: on the machine's console, in the authenticator app, on the receiver.
- **Machine description**: the hardware details a seed sends with its approval request: serial numbers, model, processor, memory, network interfaces, disks. Declared by the machine, so informational only. See the [approval protocol](approval.md).
- **Operator**: the person on site who boots the machines and types the approval codes.
- **Overlay**: the files `nexus-seed` adds to the base image: the seed's scripts, its configuration and a few packages. Alpine loads them at boot (`apkovl`), so the system itself is not rebuilt.
- **Receiver**: the HTTPS service that seeds contact at boot, run by `nexus-seed` on the computer that creates the keys. It holds the TOTP secret of each key, checks the code typed by the operator, records the machine description, and answers with the controller's public SSH key, or a refusal. Often the same machine as the controller.
- **Seed**: the live system on the key, which boots a machine, asks for approval and opens SSH to the controller. It is never installed, and runs from memory.
- **TOTP**: time-based one-time password, a 6-digit code that changes every 30 seconds, computed from a secret shared by the receiver and the authenticator app.
