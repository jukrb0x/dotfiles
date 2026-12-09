<h1>
    <samp>dotfiles<sup><code>chezmoi</code></sup></samp>
</h1>

I use one [chezmoi](https://www.chezmoi.io/) repo to carry *my taste* across macOS,
Linux, WSL, and Windows. That means the colors and fonts, the way I arrange
terminal panes, and how I move between the shell, file manager, and editor.

## How setup works

[![Shared preferences and platform settings feed one chezmoi apply flow across macOS, Linux, WSL, and Windows. Optional software and Git identity are per-machine choices.](docs/images/setup-layers.svg)](docs/images/setup-layers.svg)

- **Get a new machine ready.** `bootstrap/` prepares the platform and installs
  chezmoi.
- **Keep my setup in sync.** `chezmoi apply` combines shared and platform-specific
  settings in `home/`. Hooks use the lists in `packages/` to set up the tools the
  config depends on, through the platform's package managers.
- **Choose extras per machine.** I run the installers in `scripts/` when I want
  extra apps, fonts, or development tools on that machine.

I keep separate [personal and work Git profiles](docs/git.md#use-a-work-identity-by-directory).
Git picks the commit name and email based on the repository's directory. The
identity files stay local.

## Set up a new machine

1. Follow the setup guide for [macOS on Apple Silicon](docs/macos.md#bootstrap),
   [Linux with dnf](docs/linux.md#bootstrap), [Ubuntu on WSL](docs/wsl.md#bootstrap),
   or [Windows](docs/windows.md#bootstrap).
2. Run `chezmoi diff` to review what will change.
3. Run `chezmoi apply` when you're ready.

## Update an existing machine

Run `chezmoi update` to pull and apply changes. To review an update first, run
`chezmoi update --apply=false`, then `chezmoi diff`. Apply with `chezmoi apply`.

## Install optional software

Run `chezmoi cd`, then pick what you want on this machine.

| Platform | Apps | Fonts | Dev tools |
| --- | --- | --- | --- |
| macOS | `./scripts/install-macos-apps.sh` | `./scripts/install-macos-fonts.sh` | `./scripts/install-macos-toolchains.sh` |
| Linux and WSL | `bash ./scripts/install-linux-apps.sh` | Use the font installer on your desktop or terminal host. | `bash ./scripts/install-linux-toolchains.sh` |
| Windows | `pwsh ./scripts/install-windows-apps.ps1` | `pwsh ./scripts/install-windows-fonts.ps1` | `pwsh ./scripts/install-windows-toolchains.ps1` |

The dev tools scripts include LunarVim. Pass `--no-lvim` to skip it, or run the
[standalone LunarVim installer](docs/toolchains.md#lunarvim). See also
[optional Windows Scoop packages](docs/windows.md#scoop),
[WinGet upgrades](docs/windows.md#daily-maintenance), and
[Docker Engine on WSL](docs/wsl.md#docker-engine).

[Platform matrix](docs/platform-matrix.md) · [Yazi setup](docs/yazi.md) ·
[Local Git identity](docs/git.md) ·
[Repository notes for agents](AGENTS.md) · [What are dotfiles?](https://dotfiles.github.io/)
