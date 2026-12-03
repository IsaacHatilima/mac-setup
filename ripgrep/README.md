# ripgrep

Search file contents from the terminal with `rg`. Install on macOS using `brew install ripgrep`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./ripgrep/install.sh --check  # Preview
./ripgrep/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Missing packages are installed; existing Homebrew installations are checked for upgrades. `--check` previews the action without installing or updating anything.

Run `rg --version` to confirm installation, then use `rg 'search text'` in a project.

To update later:

```sh
brew upgrade ripgrep
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew ripgrep](https://formulae.brew.sh/formula/ripgrep).
