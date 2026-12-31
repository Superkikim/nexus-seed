# Usage

## Commands

```sh
./nexus-seed --help             # general help
./nexus-seed --version          # version
./nexus-seed create             # create a key, then start the receiver
./nexus-seed receiver           # start the receiver for the keys already created
./nexus-seed remove             # remove keys from the receiver
./nexus-seed verify             # check that a key was not modified
./nexus-seed <command> --help   # help on a command
```

Exit status: `0` on success, `1` on error, `2` on a wrong command or option. With `--once`, see [running from a script](#running-from-a-script).

`create`, `receiver`, `remove` and `verify` accept `--data-dir DIR`: see [data folder](#data-folder).

### create

```sh
./nexus-seed create [--receiver ADDRESS] [--data-dir DIR] [--once]
```

1. Builds a seed for a new key, with the address of this computer, which runs the receiver. The address is detected; give it with `--receiver` if needed.
2. Writes it to a USB key you choose and confirm (requires `sudo`), then reads the key back to check it. Internal disks are never offered, but **external disks can be, and the one you choose is erased**: check its name and size. If no key is found, it asks whether to look again, let you write the ISO yourself, or quit. To write it yourself (always in WSL), it leaves the ISO in `local_resources/seeds/<name>.iso`, waits until you say the key is written with a tool such as balenaEtcher, then deletes it. Quitting leaves no key registered.
3. Shows the key's QR code: scan it with your authenticator app. The entry appears as `nexus-seed: <name>`. It is shown only once: anyone who sees or photographs it can approve machines with the key. Once you confirm it is scanned, the screen and the terminal's scrollback are cleared. Quitting instead leaves no key registered.
4. Starts the receiver, until Ctrl-C. For each approved machine, it shows its description and the command to connect to it. To check a key meanwhile, run `verify` in another terminal.

Each key reaches the receiver on its own random port, and only works on that port.

On macOS, the system may ask whether `python3` may accept incoming connections: allow it.

### receiver

```sh
./nexus-seed receiver [--data-dir DIR] [--once]
```

Starts the receiver again, for all the keys created on this computer, until Ctrl-C. It prints each machine that boots with a key, then each approval and refusal. Approved machines are saved in `local_resources/receiver/machines/`.

The keys only work while this computer keeps the address they were created with. If it changes, do not run `create` with the new address unless you mean to replace them: it makes a new certificate, and the previous keys stop working for good, even if the old address comes back.

### remove

```sh
./nexus-seed remove [--data-dir DIR]
```

Lists the keys created on this computer. Choose the ones to remove by their numbers, separated by commas (`1,3`), then confirm. Their TOTP secrets and checksums are deleted, and machines booted with them are refused, even by a receiver already running. Then delete their entries from your authenticator app. The USB keys can be written again with `create`.

### verify

```sh
./nexus-seed verify [--data-dir DIR]
```

Lists the USB keys. Choose one: it is read back (requires `sudo`) and compared with the checksum recorded when it was created on this computer. Do it before reusing a key that left your hands: see [security](security.md#checking-a-key). A modified key must not be used: remove it and discard the USB key.

It also checks a key you wrote yourself. It cannot run in WSL, which does not see USB keys: create a new key instead.

## Data folder

`nexus-seed` keeps everything local in `local_resources/`, in its own folder, wherever you run it from: downloaded images and packages (`cache/`), ISOs to write yourself (`seeds/`), key checksums (`checksums/`), the receiver's data (`receiver/`) and the controller's SSH key and configuration (`controller/`). Elsewhere, the documentation uses these default paths.

With `--data-dir DIR`, `DIR` replaces `local_resources/` for all of it:

```sh
./nexus-seed create --data-dir ~/lab/seed-data
```

- `DIR` is created if needed. A relative path starts from the folder you run the command in. Its path cannot contain `"`, `\`, `${` or a line break.
- Keys belong to their data folder: give the same `--data-dir` to `receiver`, `remove` and `verify`.
- `create` and `receiver` show the folder when they start, and absolute paths, so the `ssh -F` command they show works from anywhere.
- Use a folder of its own: in its `cache/`, `nexus-seed` deletes old images and packages.
- It holds the TOTP secrets and the controller's private key: keep it private, and out of version control.

## Running from a script

With `--once`, the receiver started by `create` or `receiver` stops after the first approved machine, whatever its key. A wrong code does not stop it.

```sh
if ./nexus-seed receiver --data-dir ~/lab/seed-data --once; then
    cat ~/lab/seed-data/receiver/approved.json
fi
```

On approval, it saves the machine's record in `receiver/machines/`, sends its answer to the machine, copies the record to `receiver/approved.json` in the data folder, then stops. `approved.json` is deleted when a command with `--once` starts, and written in one step: it only exists if that run succeeded. The machine's address is in its `address` field.

Before that, as soon as a machine has booted and waits for its code, the receiver writes `receiver/booted.json`: the key's name (`seed_id`), the machine's address (`address`) and the time (`booted`). It is written again if another machine boots, and deleted when the command starts and when it ends: while the receiver runs, your script can tell a machine that boots from one that waits for its code.

| Exit status with `--once` | Meaning |
|---|---|
| `0` | a machine was approved, answered, and `approved.json` written |
| `1` | error, explained on standard error. This includes quitting `create` before the end, and a machine behind NAT: it is approved and recorded, but SSH cannot reach it, so `approved.json` is not written |
| `2` | wrong command or option |
| `130` | stopped with Ctrl-C, or SIGTERM |

`create` still needs an interactive terminal; `receiver` does not. To stop it from a script, send `SIGTERM` to its whole process group: signalling the `nexus-seed` process alone does not stop the receiver, and a script's background jobs ignore Ctrl-C (`SIGINT`). Give it a process group of its own, so the signal does not reach your script. Ctrl-C on your script then no longer reaches the receiver: stop it yourself. In a Bash script:

```bash
set -m                                            # one process group per background job
./nexus-seed receiver --data-dir ~/lab/seed-data --once &
receiver=$!
# ...
kill -TERM -- "-$receiver"
```

## Operator workflow

1. Run `./nexus-seed create`, write the key, scan its QR code. The receiver starts.
2. Plug the network cable and the USB key into a machine, and power it on.
3. Choose the USB key in the boot menu (often `F11` or `F12`). Secure Boot must be [disabled](installation.md#on-site).
4. The receiver prints that the machine has booted, and which entry of your authenticator app gives the code: `nexus-seed: <name>`. The screen shows the key's name and the machine's address, and once the receiver is reached, asks for a code. If it cannot be reached, the screen says why and what to check, and tries again when you press Enter. Type the current code for that key from your authenticator app.
5. The screen shows `APPROVED` and accepts SSH connections from the controller, or shows why the code was refused and asks again. The receiver shows the machine's description and the command to connect to it.
6. Leave the USB key plugged in until your tool has finished with the machine: the seed may still load drivers from it. Then move it to the next machine.

## Connecting to a machine

`create` makes the controller's SSH key once, in `local_resources/controller/`, with an SSH client configuration. From the nexus-seed folder:

```sh
ssh -F local_resources/controller/ssh_config 192.0.2.50
```

It connects as `seed`, which has full control of the machine, through `sudo` without password, and checks the machine's host key, recorded by the receiver on approval. The description of each approved machine is in `local_resources/receiver/machines/`, as JSON: see the [approval request](approval.md).

Your tool connects the same way, for example Ansible:

```sh
ansible all -i 192.0.2.50, -u seed -b --ssh-common-args "-F local_resources/controller/ssh_config" -m raw -a "apk add python3"
```

Then it takes over: see the [design](design.md#after-approval).

The controller reaches the machine at the address its request came from. If the machine is behind NAT, the receiver warns that SSH will not work as is, instead of showing the command.

## Working by hand

Connected over SSH, you can do anything with `sudo`. Any Alpine package can be installed, from Alpine's online repositories:

```sh
sudo apk add pciutils
```

The firewall lets in SSH from the controller only, and lets out DNS, NTP, HTTP and HTTPS only. Open what you need:

```sh
sudo nft add rule inet filter input ip saddr 192.0.2.10 tcp dport 8080 accept   # inbound, from 192.0.2.10
sudo nft add rule inet filter output tcp dport 22 accept                        # outbound, to any address
sudo nft list ruleset                                                           # show the rules
```

The seed runs from memory: changes to the seed itself are lost when the machine restarts. What you write to the machine's disks stays.
