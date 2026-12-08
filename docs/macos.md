# macOS

macOS setup is split into three layers:

- bootstrap: install the minimum tools needed to initialize chezmoi
- required state: apply managed dotfiles and required Homebrew packages
- optional setup: install apps, fonts, and toolchains by explicit command

`bootstrap/macos.sh` is intentionally conservative. It installs Homebrew when
missing, installs chezmoi when missing, runs `chezmoi init`, and stops before
applying changes.

## Bootstrap

Fresh machines and existing machines use the same bootstrap command:

```shell
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/jukrb0x/dotfiles/main/bootstrap/macos.sh)"
```

To initialize from a fork or private remote:

```shell
DOTFILES_REPO_URL=https://github.com/you/dotfiles.git /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/jukrb0x/dotfiles/main/bootstrap/macos.sh)"
```

The bootstrap does not run `chezmoi apply` and does not use
`chezmoi init --apply`.

## Existing Machine Migration

On an existing machine, review before changing anything:

```shell
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/jukrb0x/dotfiles/main/bootstrap/macos.sh)"
chezmoi diff
```

Back up any local files that would be replaced or materially changed. Useful
checks include:

```shell
chezmoi diff
chezmoi unmanaged
```

After reviewing the diff and making backups, apply:

```shell
chezmoi apply
```

Do not run `chezmoi init --apply` on an existing machine. The bootstrap/init,
diff, backup, apply sequence keeps local-only files and machine-specific
settings visible before they are touched.

## Daily Maintenance

Preview local source changes:

```shell
chezmoi diff
```

Apply local source changes:

```shell
chezmoi apply
```

Pull the latest repo changes and apply them:

```shell
chezmoi update
```

Open the source repo:

```shell
chezmoi cd
```

## Required Packages

Required macOS packages live in:

- `packages/Brewfile.required`
- `packages/Brewfile.macos.required`

During `chezmoi apply`, the macOS chezmoi onchange script checks that required
Homebrew packages are present and runs:

```shell
brew bundle install --file=packages/Brewfile.required
brew bundle install --file=packages/Brewfile.macos.required
```

This required layer is for tools the managed dotfiles need in order to work.
Use official Homebrew Brewfiles and `brew bundle` for macOS package management;
do not add custom macOS package text lists.

## Optional Setup

Optional setup is explicit and can be run after required state is applied.

Install optional apps:

```shell
chezmoi cd
./scripts/install-macos-apps.sh
```

Install optional fonts:

```shell
chezmoi cd
./scripts/install-macos-fonts.sh
```

Install optional toolchains:

```shell
chezmoi cd
./scripts/install-macos-toolchains.sh
```

The toolchain command also installs LunarVim through
`scripts/install-lunarvim.sh`. Pass `--no-lvim` to install toolchains only.
To install LunarVim separately after `chezmoi apply`:

```shell
chezmoi cd
bash ./scripts/install-lunarvim.sh
```

See [toolchains.md](toolchains.md#lunarvim) for the shared source manifest,
installer behavior, and platform commands.

These commands use:

- `packages/Brewfile.optional`
- `packages/Brewfile.macos.optional`
- `packages/Brewfile.fonts`
- `packages/Brewfile.toolchains`
- `packages/Brewfile.macos.toolchains`

## Local Private Config

Keep private, account-specific, or machine-specific settings out of managed
dotfiles. Use local include and hook files instead:

- `~/.gitconfig.local`: private Git identity, signing, credentials, and
  account-specific includes
- `~/.zshrc.local.pre`: zsh settings that must load before the managed zsh
  configuration
- `~/.zshrc.local`: local aliases, PATH additions, shell functions, and
  machine-only environment settings
- `~/.zprofile.local`: login-shell environment, local Homebrew or toolchain
  setup, and machine-specific profile exports

These files are intentionally not managed by this repo.

### Git Identity by Directory

The shared `~/.gitconfig` keeps common settings and includes a local file:

```gitconfig
[user]
    useConfigOnly = true

[include]
    path = ~/.gitconfig.local
```

Use `~/.gitconfig.local` to load a default personal identity, then override it
for repositories under work directories:

```gitconfig
[include]
    path = ~/.gitconfig.personal

[includeIf "gitdir:~/work/"]
    path = ~/.gitconfig.work

[includeIf "gitdir:~/dev/work/"]
    path = ~/.gitconfig.work
```

Example `~/.gitconfig.personal` (all identities below are fictional):

```gitconfig
[user]
    name = Example Developer
    email = developer@example.com
```

Example `~/.gitconfig.work`:

```gitconfig
[user]
    name = Example Work Account
    email = developer@company.example
```

Repositories under `~/work/` and `~/dev/work/`, including nested directories,
use the work identity. Other repositories use the personal identity.
Repository-specific settings in `.git/config` can override these values.
Work-only settings, such as internal Git service LFS options, can also go in
`.gitconfig.work`; keep actual internal domains and values local.

Inside a repository, check the effective identity and its source:

```shell
git config --show-origin --get user.name
git config --show-origin --get user.email
```

This selects the identity recorded in commits. Remote authentication is still
handled by SSH keys or a credential manager.

Keep `~/.gitconfig.local`, `~/.gitconfig.personal`, and `~/.gitconfig.work`
local to each machine. Do not add them to the chezmoi source repository.

## External Archives

Fresh chezmoi configurations enable external shell assets, so the first apply
downloads Oh My Zsh, Powerlevel10k, and the configured plugins. Existing
configurations remain opt-in so their `chezmoi diff` and `chezmoi apply` do not
start depending on GitHub archive downloads unexpectedly.

To let chezmoi manage shell externals on a machine, add this to that machine's
chezmoi config:

```toml
[data]
manageShellExternals = true
```

When enabled, Powerlevel10k follows the latest upstream branch archive instead
of doing a GitHub latest-release lookup during template rendering.

Fonts are not managed as chezmoi externals. Install them explicitly with
`./scripts/install-macos-fonts.sh`, which uses `packages/Brewfile.fonts`.

`setup.sh` is legacy only. Use `bootstrap/macos.sh`, `chezmoi apply`, and the
explicit optional setup scripts for current macOS setup.

## Loop Keybindings

Loop's exported keybindings are managed at
`home/dot_config/loop/keybinds.json` and deployed to
`~/.config/loop/keybinds.json` on macOS. The export includes the Command + Control
trigger, arrow shortcuts, Vim H/J/K/L shortcuts, corner combinations, cycles,
and Shift-modified screen-switching shortcuts.

After `chezmoi apply`, open Loop → Advanced → Keybinds → Import and select
`~/.config/loop/keybinds.json`. Choose Erase to replace existing bindings with
the saved set; Merge keeps existing bindings too. Loop does not automatically
load this file.

After changing shortcuts in Loop, export them from the same settings page to
`home/dot_config/loop/keybinds.json` in this repository, review the diff, and
commit the updated export. This file stores keybindings and the trigger key,
not all Loop preferences.

## Rex Keybindings

Chezmoi manages `~/.config/rex/init.lua`. After applying a change, run
**Reload Config** from the Rex command palette.

Press `Ctrl+A` for Rex shortcuts. In a pane running tmux or SSH, Rex passes
`Ctrl+A` to the terminal.

- Press `Ctrl+A`, then press or hold `Shift+H/J/K/L` to resize a Rex pane.
  The first press moves the divider and enters resize mode. Press `Esc` to
  return to typing.
- To enter resize mode without moving the divider, press `Ctrl+A`, then
  `Shift+R`.

## Kensington Konnect Trackball Settings

The Kensington Konnect local backup for the SlimBlade Pro trackball is stored
in `home/dot_config/kensington-konnect/settings.db`. Chezmoi deploys it to
`~/.config/kensington-konnect/settings.db` on macOS.

To restore on another Mac, run `chezmoi apply`, then open Konnect and choose
**Application Settings → Restore from local → Restore**. Select
`~/.config/kensington-konnect/settings.db` in the file picker.

To update the backup, use **Application Settings → Backup to local → Backup**
and save to the same path. Review the SQLite dump for private data such as
macro text or app-specific settings before adding it to this public repo.

```shell
sqlite3 -readonly ~/.config/kensington-konnect/settings.db .dump
chezmoi add ~/.config/kensington-konnect/settings.db
```
