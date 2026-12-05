# Approval request

Draft, schema version 1. Not implemented yet.

When the operator types the code, the seed sends this request to the receiver. It contains no secret apart from the one-time code.

## Request

`POST https://<receiver>/api/v1/approve` with a JSON body. The seed checks the receiver's certificate against the one stored on the key.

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
      { "name": "enp1s0", "mac": "aa:bb:cc:dd:ee:ff", "ip": "192.168.1.50" }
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
| `200` | approved | `{"controller": "192.168.1.10", "ssh_authorized_key": "ssh-ed25519 AAAA..."}` |
| `403` | wrong code, or unknown or revoked key | none |
| `429` | too many failures, try again later | none |

On approval, the receiver saves the request so that the user's tool can find the machine.
