# Development workflow

## Branches

- `main` only contains finished versions.
- Each version is developed on its own branch, `dev-<version>` (for example `dev-0.1.0`).
- A fix made directly on `main` must also be brought into the current development branch.

## Releasing a version

1. Check that `VERSION` in the `nexus-seed` script holds the version being released.
2. Merge `dev-<version>` into `main`.
3. Tag `main` with the version number.
4. Delete the development branch.
5. Create the next one, such as `dev-0.2.0` (features) or `dev-0.1.1` (fixes).

## Versioning

[Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`, without alpha or beta suffixes. While the major number is `0`, anything may still change.

Tags are the bare version number, with no `v` prefix: `0.1.0`.

## Commit messages

[Conventional Commits](https://www.conventionalcommits.org): `feat:`, `fix:`, `docs:`, `chore:`.
