#!/usr/bin/env python3
"""Example nexus-seed receiver: saves each announced machine as a JSON file."""

import hashlib
import hmac
import json
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
MACHINES = FOLDER / "machines"
MAX_AGE = 300  # seconds


def signature_is_valid(secret, timestamp, signature, body):
    expected = hmac.new(secret, timestamp.encode() + b"." + body, hashlib.sha256)
    if not hmac.compare_digest(expected.hexdigest().encode(), signature.encode()):
        return False
    return timestamp.isdigit() and abs(time.time() - int(timestamp)) <= MAX_AGE


class Handler(BaseHTTPRequestHandler):
    timeout = 15
    secret = b""

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", ""))
            if self.path != "/announce" or not 0 < length <= 65536:
                raise ValueError
            body = self.rfile.read(length)
            if not signature_is_valid(self.secret,
                                      self.headers.get("X-Nexus-Timestamp", ""),
                                      self.headers.get("X-Nexus-Signature", ""),
                                      body):
                return self.send_error(401)
            record = json.loads(body)
            # The id becomes a file name: accept safe characters only.
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", record["id"]):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        path = MACHINES / f"{record['id']}.json"
        path.write_text(json.dumps(record, indent=2) + "\n")
        print(f"Machine announced from {self.client_address[0]}: {path}", flush=True)
        self.send_response(200)
        self.end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    Handler.secret = (FOLDER / "secret").read_text().strip().encode()
    if not Handler.secret:
        sys.exit("The secret file is empty.")
    MACHINES.mkdir(exist_ok=True)
    print(f"Listening on port {port}", flush=True)
    try:
        ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
