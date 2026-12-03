# Rust

Install Rust, Cargo, and rustup on macOS using the official installer:

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

Included in the main `./install.sh`. To run this component on its own:

```sh
./rust/install.sh --check  # Preview
./rust/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Homebrew is not required for this module. The wrapper downloads the complete upstream script to a temporary file before running it with `sh`, then removes the temporary file. A fresh installation keeps rustup's interactive prompt so you can select its defaults or customize the toolchain.

An existing rustup installation is updated with `rustup update`. The wrapper checks PATH and then `~/.cargo/bin/rustup`, or `$CARGO_HOME/bin/rustup` when `CARGO_HOME` is set. Open a new terminal afterward to pick up the installer’s PATH configuration.

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Source: [official rustup installer](https://sh.rustup.rs).
