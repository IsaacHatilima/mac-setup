# LocalSend

Share files between devices across different operating systems. Install on macOS using `brew install --cask localsend`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./localsend/install.sh --check  # Preview
./localsend/install.sh          # Install or update
```

Run as your normal user, without `sudo`. An existing Homebrew installation is upgraded with `--greedy`, including apps that update themselves. If no Homebrew receipt exists, setup installs the cask with `--force` so a manually installed app bundle can be replaced with the current release. Preferences are not removed. `--check` previews the action without installing or updating anything.

Open LocalSend from Applications and on the other device to start sharing files.

To update later:

```sh
brew upgrade --cask --greedy localsend
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew localsend](https://formulae.brew.sh/cask/localsend).
