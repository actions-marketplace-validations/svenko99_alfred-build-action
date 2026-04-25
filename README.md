# Build Alfred Workflow

A GitHub Action that packages an [Alfred](https://www.alfredapp.com/) workflow directory into a distributable `.alfredworkflow` file.

It does what the [official packaging guide](https://www.alfredforum.com/topic/9873-how-to-package-workflows-via-the-command-line/) recommends: zips the workflow contents, blanks any variables listed in `variablesdontexport`, and excludes `prefs.plist`. Runs on `ubuntu-latest`.

## Usage

```yaml
- uses: actions/checkout@v4
- uses: svenko99/alfred-build-action@v1
  id: build
- uses: softprops/action-gh-release@v2
  with:
    files: ${{ steps.build.outputs.workflow-file }}
```

By default, the action expects your workflow source in a `workflow/` directory at the repo root.

## Inputs

| Name | Required | Default | Description |
|------|----------|---------|-------------|
| `workflow-dir` | no | `workflow` | Path to the Alfred workflow directory. Must contain `info.plist`. |
| `output-path` | no | `<name>.alfredworkflow` in the working directory | Output file path. `<name>` is read from `info.plist`. |

## Outputs

| Name | Description |
|------|-------------|
| `workflow-file` | Absolute path to the generated `.alfredworkflow` file. |
| `workflow-name` | Workflow name read from `info.plist`. |
| `version` | Version string from `info.plist` (empty if unset). |
| `bundleid` | Bundle identifier from `info.plist` (empty if unset). |

## Full release example

Triggered on a tag push (e.g. `git tag v2026.1 && git push --tags`):

```yaml
name: Release
on:
  push:
    tags: ['v*']

jobs:
  release:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
      - uses: svenko99/alfred-build-action@v1
        id: build
      - uses: softprops/action-gh-release@v2
        with:
          files: ${{ steps.build.outputs.workflow-file }}
          name: ${{ steps.build.outputs.workflow-name }} ${{ github.ref_name }}
          generate_release_notes: true
```

## Layout

A typical repo using this action:

```
my-alfred-workflow/
├── .github/workflows/release.yml
├── workflow/
│   ├── info.plist
│   ├── icon.png
│   └── ...
└── README.md
```

## Local development

The `workflow/` directory is the source of truth. Symlink it into Alfred's preferences so edits are live in Alfred without a build step:

```bash
ln -s "$(pwd)/workflow" \
  "$HOME/Library/Application Support/Alfred/Alfred.alfredpreferences/workflows/user.workflow.<UUID>"
```

Replace `<UUID>` with the bundle's UUID (any unique value for a new workflow; match the existing folder name if migrating one Alfred already knows about). `prefs.plist` is written by Alfred at runtime — gitignore it.

## License

MIT
