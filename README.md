# TypeWhisper Term Packs

Shared remote term pack catalog for TypeWhisper macOS and Windows.

The apps keep their own built-in packs for broad developer and general-purpose
vocabulary. This repository owns remote/community packs, including paid
industry packs that must be gated by the app license layer.

## Catalog

Each file in `termpacks/` is assembled into `termpacks.json` and published from
the `gh-pages` branch:

```text
https://typewhisper.github.io/typewhisper-termpacks/termpacks.json
```

## Schema

Required fields:

- `id`
- `name`
- `description`
- `icon`
- `version`
- `author`
- `terms` or `corrections`

Optional fields:

- `names`
- `descriptions`
- `requiresCommercialLicense`

`requiresCommercialLicense: true` means the apps may fetch the pack metadata,
but must only show or activate the pack for users with an active commercial
license.

## Validate

```sh
python3 scripts/assemble_termpacks.py /tmp/termpacks.json
```
