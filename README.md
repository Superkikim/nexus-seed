# nexus-seed

Build headless, hardened OS install images in one command. Pick a release, inject your SSH key, boot any machine straight onto your LAN. Debian-based distributions first.

> **Status:** early stage. The goals below describe what the project is meant to do; no build tooling is available yet.

## Goals

- **One command:** build a ready-to-boot install image without manual steps.
- **Headless:** no screen or keyboard needed on the target machine.
- **Hardened:** secure defaults from the first boot.
- **Your SSH key:** injected at build time, so you can log in right away.
- **LAN-ready:** the machine boots straight onto your network.
- **Debian-based first:** other distributions may follow.

## Documentation

- [Development workflow](docs/development.md)

## License

[MIT](LICENSE)
