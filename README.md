# MacSetup

Reusable setup tools for macOS development environments. Each component lives in its own folder and includes its installer and documentation.

## Choose what to install

From the MacSetup project folder:

```sh
./install                  # Open the tool checklist
./install --alias          # Enable developer aliases if terminal setup is selected
./install --check          # Choose tools, then preview without installing
./install --all            # Install/update everything without the checklist
./install --all --check    # Preview every tool without the checklist
```

The first option, **All tools**, is selected by default. Press **Enter** to install everything, or use **Up/Down** to move and **Space** to select individual tools. Selecting an individual tool clears All; selecting All clears the individual selections. The list scrolls to reach every tool. Press **Esc**, **q**, or **Ctrl+C** to cancel without installing anything. An empty selection cannot start installation.

The **Create Development folder (~/Development)** option creates that folder in the current user's home directory and preserves existing contents. Terminal setup uses the same folder for its shortcuts and project navigation. It is included in All tools; selecting it alone creates the folder without installing packages. See the [folder setup documentation](development-folder/README.md).

The checklist runs with the Bash included in macOS, before downloading or installing any dependencies. It requires an interactive terminal. For scripts or redirected input, use `./install --all`. The existing `./install.sh` command still installs everything without opening the menu and supports `--alias` and `--check`; `./install.sh --interactive` opens the same checklist.

Run as your normal user, without `sudo`. If your selection includes tools, the script handles setup in this order:

1. **Homebrew** — installed first through its official installer when missing; an existing installation is reused.
2. **Python 3.9+** — installed with `brew install python`, checked for upgrades with `brew upgrade python`, or repaired with `brew reinstall python` if the installed version is unusable. Homebrew's directories are added to `PATH` for every component installer.
3. **Terminal setup, if selected** — installs its remaining dependencies, configures iTerm2 and zsh, and creates `~/Development`.
4. **Development folder, if selected** — creates `~/Development` for the current user.
5. **Selected applications and CLIs** — installs or updates only your chosen tools. All tools includes every application and CLI listed below, except the standalone Lerd setup.

T3 Code includes both its CLI and desktop app. Rust keeps its upstream interactive installation prompt on a fresh install.

`--alias` is passed only to terminal setup when it is selected. The aliases are disabled on a fresh default install and retained on later runs once enabled. The root `--check` prints the selected installation plan without invoking any component, downloading packages, or changing configuration. Homebrew and Python are prepared automatically for tool installations; you do not need to select or install them beforehand. Folder-only setup skips this preparation. Use an individual component's `--check` for its detailed checks.

Each component checks for an existing installation: missing software is installed and existing software is updated. Homebrew casks use `brew upgrade --cask --greedy` so apps with their own updater are checked too. When an app was installed manually and has no Homebrew receipt, the cask installer replaces its app bundle with the current release using `--force`; it does not run an uninstall or remove preferences.

Installation stops if Python setup fails, before any component installer runs, or at the first genuine installation/update error. Resolve that error and rerun the same command. Open each application or CLI afterward to finish its own setup and sign-in.

## Terminal

[MacSetup Terminal](terminal/README.md) configures iTerm2 and zsh with three themes, a Git-aware prompt, project navigation, file previews, and history search. Setup creates `~/Development` for your projects and preserves an existing folder and its contents.

From this project folder, run:

```sh
./terminal/setup.sh --check  # Preview the installation
./terminal/setup.sh          # Install
./terminal/setup.sh --alias  # Install with the optional developer aliases
```

You can also double-click `terminal/Install.command` in Finder.

Validate the terminal package:

```sh
./terminal/verify.sh
```

See the [terminal documentation](terminal/README.md) for dependencies, shortcuts, custom project locations, backups, and uninstall instructions.

The optional `--alias` flag enables the supplied PHP/Laravel, Git, Python, act, and Expo aliases through `.zshrc`, plus `developer` to change directory to `~/Development`. They are disabled on a fresh default install and retained on later runs once enabled.

## Lerd

Lerd is not part of `./install.sh`; run its installer on its own when you need it. [Lerd setup](leard/README.md) updates an existing standalone Lerd with `lerd update`, upgrades a Homebrew installation, or installs Lerd through Homebrew when missing. Homebrew installations then run `lerd install` to apply the local environment configuration, including Podman, `.test` DNS, and HTTPS. A fresh installation requires Homebrew.

```sh
./leard/install.sh --check  # Preview the installation
./leard/install.sh          # Install and configure
./leard/verify.sh           # Run isolated installer checks
```

## Raycast

[Raycast setup](raycast/README.md) installs Raycast through Homebrew. Homebrew must already be installed when running this component on its own; `./install.sh` prepares it automatically.

```sh
./raycast/install.sh --check  # Preview the installation
./raycast/install.sh          # Install Raycast
```

## More applications and CLI tools

Each application and CLI tool has its own installer and documentation:

- [Rectangle](rectangle/README.md) — `brew install --cask rectangle`, plus the supplied shortcut and preference export, imported when Rectangle next starts.
- [Bruno](bruno/README.md) — `brew install --cask bruno`.
- [T3 Code](t3codes/README.md) — the official `t3` CLI installer and `brew install --cask t3-code` for the desktop app.
- [Codex CLI](codex/README.md) — the official standalone installer.
- [Claude Code CLI](claude/README.md) — the official native installer.
- [Claude desktop app](claude-app/README.md) — `brew install --cask claude`, separately selectable beside its CLI; Claude Code is available in the app's Code tab.
- [JetBrains DataGrip](datagrip/README.md) — `brew install --cask datagrip`.
- [CaskHub](caskhub/README.md) — `brew install --cask caskhub`.
- [Vorssaint](vorssaint/README.md) — `brew install --cask vorssaint`, plus the supplied preferences, applied while Vorssaint is closed with an existing-settings backup.
- [Obsidian](obsidian/README.md) — `brew install --cask obsidian`.
- [Brave Browser](brave/README.md) — `brew install --cask brave-browser`.
- [Spotify](spotify/README.md) — `brew install --cask spotify`.
- [Rust](rust/README.md) — Rust, Cargo, and rustup through the official `https://sh.rustup.rs` installer.
- [Laravel CLI](laravel/README.md) — the official `https://laravel.com/install.sh` installer.
- [Zed](zed/README.md) — `brew install --cask zed`, plus the supplied editor settings, with a backup of existing settings and automatic PHP/Material Icon Theme extension installation when Zed starts.
- [GitHub CLI](gh/README.md) — `brew install gh` for GitHub access from the terminal; sign in afterward with `gh auth login`.
- [ripgrep](ripgrep/README.md) — `brew install ripgrep` for searching file contents with `rg`.
- [fd](fd/README.md) — `brew install fd` for finding files and directories.
- [jq](jq/README.md) — `brew install jq` for reading, filtering, and transforming JSON.
- [OrbStack](orbstack/README.md) — `brew install --cask orbstack` for Docker containers; requires macOS 14 or newer. Open the app to finish setup.
- [Shottr](shottr/README.md) — `brew install --cask shottr` for screenshot capture, measurements, and annotations.
- [LocalSend](localsend/README.md) — `brew install --cask localsend` for sharing files across devices and operating systems.
- [Stats](stats/README.md) — `brew install --cask stats` for system monitoring in the menu bar.

Run a selected app's installer from the project folder, for example:

```sh
./rectangle/install.sh --check  # Preview
./rectangle/install.sh          # Install
```

Individual Homebrew installers require Homebrew to be installed already; the root `./install.sh` prepares it first. They install or upgrade their configured packages. Existing Codex and Claude CLIs use their update commands; recognized Homebrew/npm installations update through the owning package manager. T3 Code reruns its official CLI installer or updates its npm installation, and updates the desktop cask independently. Rust uses `rustup update` when rustup is already installed; Laravel reruns its official installer. Missing CLIs use fully downloaded upstream scripts. All support `--check`, which never installs or updates software. Run installers as your normal user, without `sudo`, then open each app or CLI to finish its own setup.

Keep the full checkout: the new app installers share `scripts/install-common.sh`.

## Mac Cleaner

[Mac Cleaner](mac-cleaner/README.md) finds Xcode caches, project build artifacts (`node_modules`, `.next`, `Pods`, Composer `vendor`, …), package-manager caches, and app caches, and reports their size. It deletes nothing unless you pass `--clean`, and it asks once per category.

```sh
./mac-cleaner/mac-clean.sh          # Preview what can be freed
./mac-cleaner/mac-clean.sh --clean  # Delete, asking per category
```

## Verification

```sh
./verify.sh
```

Runs shell syntax checks, terminal tests, Lerd installer tests, shared app-installer tests, settings-import tests, root-installer orchestration and interactive checklist tests, and Mac Cleaner tests. Package-manager, download, preference-import, and orchestration tests use isolated stand-ins; they do not install applications, change your app settings, or run the real upstream installers.
