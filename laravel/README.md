# Laravel CLI

Install the Laravel CLI on macOS using the official installer:

```sh
curl -fsSL https://laravel.com/install.sh | sh
```

Included in the main `./install.sh`. To run this component on its own:

```sh
./laravel/install.sh --check  # Preview
./laravel/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Homebrew is not required for this module. The wrapper downloads the complete upstream script to a temporary file before running it with `sh`, then removes the temporary file.

Rerunning this component uses the official installer again to install the current release, including when a `laravel` command already exists. The upstream installer defaults to `~/.laravel/bin` and supports `LARAVEL_CLI_INSTALL_DIR` for a custom destination. Open a new terminal afterward to pick up its PATH configuration.

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Source: [official Laravel CLI installer](https://laravel.com/install.sh).
