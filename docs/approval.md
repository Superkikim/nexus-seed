# Approval request

Schema version 1.

When the operator types the code, the seed sends this request to the receiver. It contains no secret apart from the time-limited code.

## Request

`POST https://<receiver>:<port>/api/v1/approve` with a JSON body, where `<port>` is the key's own port. The seed checks the receiver's certificate against the one stored on the key.

```json
{
  "schema": 1,
  "seed_version": "0.1.0",
  "seed_id": "K7MQ2X",
  "code": "123456",
  "ssh_host_key": "ssh-ed25519 AAAA...",
  "machine": {
    "manufacturer": "Dell Inc.",
    "model": "PowerEdge R760",
    "system_serial": "ABC1234",
    "board_serial": "...",
    "system_uuid": "...",
    "cpu": { "model": "...", "cores": 16, "threads": 32 },
    "memory_bytes": 68719476736,
    "interfaces": [
      { "name": "eth0", "mac": "aa:bb:cc:dd:ee:ff", "ip": "192.0.2.50", "link": "up", "driver": "igb" }
    ],
    "disks": [
      { "name": "nvme0n1", "model": "...", "serial": "...", "size_bytes": 2000398934016, "usb": false }
    ]
  }
}
```

- `seed_id`: the name of the USB key.
- `ssh_host_key`: the machine's SSH host key, created at boot.
- `interfaces`: the physical network interfaces, with their first IPv4 address, link state and driver.
- `disks`: every disk, the USB key included (`"usb": true`). Sizes in bytes.
- `memory_bytes`: the memory available to the system, slightly less than installed.

Hardware details are declared by the machine and can be faked: use them for information, not as proof of identity. Some values may be empty or placeholders, such as `To Be Filled By O.E.M.` or `System Serial Number` on self-built machines.

## Responses

| Status | Meaning | Body |
|---|---|---|
| `200` | approved | `{"approved": true, "controller": "192.0.2.10", "ssh_authorized_key": "ssh-ed25519 AAAA..."}` |
| `400` | malformed request | none |
| `403` | wrong code, unknown or revoked key, or not the key's port | none |
| `429` | 3 wrong codes in a row: wait 60 seconds | none |

On approval, the receiver:

- saves the request, with the machine's address and the approval time, in `local_resources/receiver/machines/<key>-<time>.json`, for your tool to read (`local_resources/` is the default [data folder](usage.md#data-folder));
- records the machine's host key for its address in `local_resources/controller/known_hosts`;
- shows the machine's description and the command to connect to it, or a warning when the machine is behind NAT: its own addresses do not include the one its request came from, so the controller cannot reach it directly.

With `--once`, the receiver then copies this record to `receiver/approved.json`, unless the machine is behind NAT, and stops: see [running from a script](usage.md#running-from-a-script).

The seed then accepts SSH connections from the `controller` address only, to the `seed` account with the `ssh_authorized_key` only.

## Boot notice

As soon as it has a network address, before the operator types the code, the seed sends `POST https://<receiver>:<port>/api/v1/boot` with the same body, without `code` and `ssh_host_key`. The receiver shows that the machine has booted and is waiting for its code, and which entry of the authenticator app gives it. With `--once`, it also writes `receiver/booted.json`: see [running from a script](usage.md#running-from-a-script). The seed asks for the code only once the receiver is reached. Otherwise it shows why, with what to check, and tries again when the operator presses Enter: the receiver cannot be reached, its certificate is not accepted (check the machine's clock), or it refused the key (`403`: the seed stops).

| Status | Meaning |
|---|---|
| `200` | received: `{"received": true}` |
| `400` | malformed request |
| `403` | unknown or revoked key, or not the key's port |
