# GitHub CLI

GitHub access from the terminal. Install on macOS using `brew install gh`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./gh/install.sh --check  # Preview
./gh/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Missing packages are installed; existing Homebrew installations are checked for upgrades. `--check` previews the action without installing or updating anything.

After installation, run `gh auth login` to sign in to GitHub.

To update later:

```sh
brew upgrade gh
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew gh](https://formulae.brew.sh/formula/gh).
