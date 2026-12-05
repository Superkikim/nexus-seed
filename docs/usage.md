# Usage

## Commands

```sh
./nexus-seed --help           # general help
./nexus-seed --version        # version
./nexus-seed create --help    # help on creating a key
./nexus-seed create           # create a key
```

`create` currently builds a prototype seed and writes it to a USB key you choose and confirm (requires `sudo`), then reads the key back to check it. Internal disks are never offered. If the seed is not written (skipped, or in WSL), its ISO is kept in `local_resources/seeds/<name>.iso`, to write with a tool such as balenaEtcher.

The prototype boots to the approval prompt, accepts any 6-digit code, and does not open SSH yet. The planned form is:

```sh
./nexus-seed create --receiver 192.0.2.10
```

Also planned, to check a key before reusing it (see [security](security.md#checking-a-key)):

```sh
./nexus-seed verify
```

Exit status: `0` on success, `1` on error, `2` on a wrong command or option.

## Operator workflow

Planned for 0.1.0, for any number of machines.

**Before going on site**

1. Start the receiver on the controller.
2. Create one or more keys. For each key, scan the QR code shown by `nexus-seed create` with your authenticator app: the entry appears as `nexus-seed: <name>`. Write the key's name on it.

**At each machine**

1. Plug in the network cable and the USB key, and power on.
2. Choose the USB key in the boot menu (often `F11` or `F12`).
3. The screen shows the key's name and asks for a code. Type the current code for that key from your authenticator app.
4. The screen shows `APPROVED` and the machine's address, or `REJECTED` and asks again.
5. Once approved, the USB key can be moved to the next machine.

**From the controller**

The approved machines are listed by the receiver. Your tool connects to them over SSH and takes over. See the [design](design.md#after-approval) for the recommended first steps.
