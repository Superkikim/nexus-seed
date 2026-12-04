# Example receiver

> **Outdated:** this receiver uses a shared secret and will be rewritten for TOTP approval, as described in the [design](../docs/design.md).

Receives the [announcement](../docs/approval.md) of a seed and saves it as a JSON file. Needs Python 3 and `openssl`.

```sh
./receiver/create-receiver.sh            # creates ~/nexus-receiver
python3 ~/nexus-receiver/nexus_receiver.py
```

Each machine is saved in `~/nexus-receiver/machines/`. Give another folder to the script, or another port to the receiver (default 8080), if needed.

The script also creates `secret`, used to check that announcements come from your seeds. To change it, delete the file, run the script again, restart the receiver and prepare your USB keys again.

To test it, from the same computer:

```sh
body='{"schema": 1, "id": "test-machine"}'
now=$(date +%s)
sig=$(printf '%s.%s' "$now" "$body" | openssl dgst -sha256 -hmac "$(cat ~/nexus-receiver/secret)" | awk '{print $NF}')
curl -i -H "X-Nexus-Timestamp: $now" -H "X-Nexus-Signature: $sig" --data "$body" http://localhost:8080/announce
```
