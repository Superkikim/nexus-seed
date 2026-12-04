# nexus-seed

A hardened, bootable Debian USB seed that brings bare-metal machines under the control of your automation tool.

> **Status:** under development (0.1.0). Only the dependency check of `nexus-seed create` works so far. Platforms are listed as tested once validated: see [installation](docs/installation.md#supported-platforms).

## How it works

1. `nexus-seed create` prepares a USB key from the official Debian live image.
2. You boot a machine on it. The seed asks for a code from your authenticator app.
3. Once the code is approved, the seed opens SSH to your controller only.
4. Your tool (Ansible, OpenTofu, a Python script) takes over.

The USB key holds no secret: lost or copied, it is useless without your authenticator.

## Documentation

| Page | Content |
|---|---|
| [Installation](docs/installation.md) | Requirements, supported platforms, dependencies |
| [Usage](docs/usage.md) | Commands and the operator workflow |
| [Design](docs/design.md) | How the seed works, step by step |
| [Security](docs/security.md) | What is protected, and the remaining risks |
| [Approval protocol](docs/approval.md) | Request format, to write your own receiver |
| [Development](docs/development.md) | Branches, versions, releases |

## License

[MIT](LICENSE) © Akim Sissaoui
