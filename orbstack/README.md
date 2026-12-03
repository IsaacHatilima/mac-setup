# OrbStack

Run Docker containers on macOS. Install on macOS using `brew install --cask orbstack`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./orbstack/install.sh --check  # Preview
./orbstack/install.sh          # Install or update
```

Run as your normal user, without `sudo`. An existing Homebrew installation is upgraded with `--greedy`, including apps that update themselves. If no Homebrew receipt exists, setup installs the cask with `--force` so a manually installed app bundle can be replaced with the current release. Preferences are not removed. `--check` previews the action without installing or updating anything.

Requires macOS 14 or newer. Open OrbStack from Applications to finish its initial setup.

To update later:

```sh
brew upgrade --cask --greedy orbstack
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew orbstack](https://formulae.brew.sh/cask/orbstack).
