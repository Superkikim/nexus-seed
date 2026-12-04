# nexus-seed

A hardened, bootable Debian USB seed that announces bare-metal machines to your automation tool.

> **Status:** early stage. The goals below describe what the project is meant to do; no tooling is available yet.

## Goals

- **One command:** prepare a bootable USB key without manual steps.
- **Live system:** nothing is installed by the seed itself.
- **Headless:** no screen or keyboard needed on the target machine.
- **Approved on site:** the operator types a code from an authenticator app on the console.
- **Nothing secret on the key:** a lost or copied key is useless on its own.
- **Hardened:** firewalled before it reaches the network, SSH by key only, opened to the controller after approval.
- **Tool-agnostic:** everything else is done over SSH. Ansible comes first.

## Requirements

- To create a key: Bash, `curl`, `xorriso`, `qrencode`.
- On the controller: Python 3 for the receiver.
- On site: console access to each machine (screen and keyboard, or a BMC virtual console), and an authenticator app.

## Base image

nexus-seed is built on the official Debian live image, which includes non-free firmware for broader hardware support. The project itself is open source.

## Documentation

- [Design](docs/design.md)
- [Approval request](docs/approval.md)
- [Development workflow](docs/development.md)

## License

[MIT](LICENSE)
