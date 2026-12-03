# jq

Read, filter, and transform JSON from the terminal. Install on macOS using `brew install jq`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./jq/install.sh --check  # Preview
./jq/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Missing packages are installed; existing Homebrew installations are checked for upgrades. `--check` previews the action without installing or updating anything.

Run `jq --version` to confirm installation, then use `jq '.' file.json` to format a JSON file.

To update later:

```sh
brew upgrade jq
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew jq](https://formulae.brew.sh/formula/jq).
