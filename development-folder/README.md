# Create Development folder

Creates `~/Development` in the current user's home folder. For example, a home folder of `/Users/isaachatilima` gets `/Users/isaachatilima/Development`; the username is not hardcoded.

Select **Create Development folder (~/Development)** in `./install`. It is also included in All tools. Selecting only this option requires no Homebrew or Python and installs no packages.

From the MacSetup project folder:

```sh
./development-folder/install.sh --check  # Preview the folder path
./development-folder/install.sh          # Create the folder if missing
```

Run as your normal user, without `sudo`. An existing folder and its contents are preserved. If the path is occupied by a file, setup fails without replacing it. `--check` creates nothing.

Terminal setup creates this same folder if needed. Its `dev` shortcut, optional `developer` alias, and project picker use `~/Development` by default.

Keep the full MacSetup checkout: the installer uses `scripts/install-common.sh`.
