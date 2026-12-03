# fd

Find files and directories from the terminal. Install on macOS using `brew install fd`.

Included in the root `./install.sh`, which prepares Homebrew first. To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./fd/install.sh --check  # Preview
./fd/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Missing packages are installed; existing Homebrew installations are checked for upgrades. `--check` previews the action without installing or updating anything.

Run `fd --version` to confirm installation, then use `fd 'filename'` in a project.

To update later:

```sh
brew upgrade fd
```

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Package details: [Homebrew fd](https://formulae.brew.sh/formula/fd).
