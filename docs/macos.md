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

The required package hook runs on the first `chezmoi apply` and after changes
to either required Brewfile or the hook itself. It uses `--no-upgrade` to skip
routine upgrades. Homebrew may still update dependencies when installing a
missing package.

To install required packages manually, run these commands from the checkout:

```shell
brew bundle install --file=packages/Brewfile.required --no-upgrade
brew bundle install --file=packages/Brewfile.macos.required --no-upgrade
```

This required layer is for tools the managed dotfiles need in order to work.
Use official Homebrew Brewfiles and `brew bundle` for macOS package management;
do not add custom macOS package text lists.

## Optional Setup

After applying the required setup, use the [optional macOS install commands](../README.md#install-optional-software)
for apps, fonts, or development tools. See the [LunarVim guide](toolchains.md#lunarvim)
for the standalone installer and the shared version manifest.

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

See [Use a work identity by directory](git.md#use-a-work-identity-by-directory)
for the local include files and how to verify the active identity.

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

Use the [optional macOS font installer](../README.md#install-optional-software)
for the fonts listed in `packages/Brewfile.fonts` and the pinned OpenMono release.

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
