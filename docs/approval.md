# Approval request

Schema version 1. Implemented without SSH yet: the seed does not send `ssh_host_key` nor every machine field below, and the receiver answers `{"approved": true}`.

When the operator types the code, the seed sends this request to the receiver. It contains no secret apart from the one-time code.

## Request

`POST https://<receiver>:<port>/api/v1/approve` with a JSON body, where `<port>` is the key's own port. The seed checks the receiver's certificate against the one stored on the key.

```json
{
  "schema": 1,
  "seed_version": "0.1.0",
  "seed_id": "name of the USB key, for example K7MQ2X",
  "code": "123456",
  "ssh_host_key": "ssh-ed25519 AAAA...",
  "machine": {
    "system_serial": "ABC1234",
    "board_serial": "...",
    "system_uuid": "...",
    "manufacturer": "Dell Inc.",
    "model": "PowerEdge R760",
    "cpu": { "model": "...", "cores": 16 },
    "memory_bytes": 68719476736,
    "interfaces": [
      { "name": "enp1s0", "mac": "aa:bb:cc:dd:ee:ff", "ip": "192.0.2.50" }
    ],
    "disks": [
      { "id": "/dev/disk/by-id/...", "size_bytes": 2000398934016 }
    ]
  }
}
```

Hardware details are declared by the machine and can be faked: use them for information, not as proof of identity. Some values may be empty or placeholders, such as `To Be Filled By O.E.M.` on self-built machines.

## Responses

| Status | Meaning | Body |
|---|---|---|
| `200` | approved | `{"controller": "192.0.2.10", "ssh_authorized_key": "ssh-ed25519 AAAA..."}` |
| `400` | malformed request | none |
| `403` | wrong code, unknown or revoked key, or not the key's port | none |
| `429` | 3 wrong codes in a row: wait 60 seconds | none |

On approval, the receiver saves the request so that the user's tool can find the machine.

## Boot notice

As soon as it has a network address, before the operator types the code, the seed sends `POST https://<receiver>:<port>/api/v1/boot` with the same body, without `code`. The receiver shows that the machine has booted and is waiting for its code. The seed shows whether the receiver was reached.

| Status | Meaning |
|---|---|
| `200` | received: `{"received": true}` |
| `400` | malformed request |
| `403` | unknown or revoked key, or not the key's port |
