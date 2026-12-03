# Claude desktop app

Install Claude Desktop with `brew install --cask claude`. Claude Code's desktop interface is the **Code** tab inside this app.

The app is a separate choice immediately after [Claude Code CLI](../claude/README.md) in `./install`, and is included in All tools. Selecting it does not select the CLI.

To run this component on its own, Homebrew must already be installed. From the MacSetup project folder:

```sh
./claude-app/install.sh --check  # Preview
./claude-app/install.sh          # Install or update
```

Run as your normal user, without `sudo`. Existing Homebrew installations are checked for upgrades with `--greedy`. If no Homebrew receipt exists, setup uses `--force` to replace an existing manually installed app bundle without removing preferences. Open Claude from Applications, sign in, and select Code to use Claude Code on desktop.

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.

Sources: [Homebrew claude](https://formulae.brew.sh/cask/claude), [Claude Code desktop documentation](https://code.claude.com/docs/en/desktop).
