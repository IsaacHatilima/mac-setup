# Stats

Monitor your system from the macOS menu bar. Install on macOS using `brew install --cask stats`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./stats/install.sh --check  # Preview
./stats/install.sh          # Install or update
```

Run as your normal user, without `sudo`. An existing Homebrew installation is upgraded with `--greedy`, including apps that update themselves. If no Homebrew receipt exists, setup installs the cask with `--force` so a manually installed app bundle can be replaced with the current release. Preferences are not removed. `--check` previews the action without installing or updating anything.

Open Stats from Applications and choose the monitors you want to display.

To update later:

```sh
brew upgrade --cask --greedy stats
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew stats](https://formulae.brew.sh/cask/stats).
