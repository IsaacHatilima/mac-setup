# Zed

Install or update Zed through Homebrew and apply the supplied editor settings. Included in the main `./install.sh`.

```sh
./zed/install.sh --check  # Preview without installing or changing settings
./zed/install.sh          # Install/update Zed and apply settings
```

Run as your normal user, without `sudo`. Homebrew is required. This module installs Homebrew Python if it is missing, for settings validation and backups.

The app uses `brew install --cask zed` when missing and `brew upgrade --cask --greedy zed` when already managed by Homebrew. A manually installed app can be adopted with `--force`, following the shared installer behavior.

The installer validates [settings.json](settings.json), then copies it to `~/.config/zed/settings.json` after the app installation succeeds. The supplied comments and trailing commas are preserved. Existing settings are replaced after an exact backup is saved under `~/.local/share/macsetup-zed/backups/<timestamp>/settings.json`. Matching settings are left untouched on repeat runs. Symlinked settings files and paths outside your home are rejected before the app is changed.

The settings include the supplied TypeScript/TSX `vp fmt` formatter, PHP Tools and Pint, worktree exclusions, project panel layout, Ayu themes, typography, autosave, wrapping, inlay hints, and Codex/Claude registry agents. The only addition is `auto_install_extensions` for `php` and `material-icon-theme`, so Zed installs those dependencies when it starts.

The project must provide `./node_modules/.bin/vp` and `./vendor/bin/pint` for the external formatters. Complete any agent sign-in in Zed. This module does not install project dependencies or create projects.

To restore previous settings, quit Zed and copy the desired backup over `~/.config/zed/settings.json`, then reopen it. The installer does not change `keymap.json` or project-level `.zed/settings.json` files.

Keep the full MacSetup checkout: this module uses `scripts/install-common.sh` and `zed/configure.py`.

Sources: [Homebrew Zed cask](https://formulae.brew.sh/cask/zed), [Zed settings](https://zed.dev/docs/configuring-zed), [settings location](https://zed.dev/faq), [PHP support](https://zed.dev/docs/languages/php), [Material Icon Theme](https://zed.dev/extensions/material-icon-theme).
