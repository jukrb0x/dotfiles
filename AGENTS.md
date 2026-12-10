# Working on these dotfiles

## Keep platforms consistent

- Start with shared configuration in `home/`. Use `home/.chezmoiignore.tmpl` and template conditions to control deployment. Put other platform differences in the manifests or integrations that need them. Keep commands and shortcuts consistent where the tools support them.
- Keep Yazi on one shared configuration with `YAZI_CONFIG_HOME` set on Windows. Keep tmux, PSMUX, and RMUX in their native formats with comparable shortcuts.
- Keep `bootstrap/` focused on preparing chezmoi. Use the existing package manager and required manifests for dependencies managed configs need. Put optional apps, fonts, language runtimes, and LunarVim behind explicit installers in `scripts/`. Add automation for a concrete workflow. Reuse existing installers and keep each runnable on its own.
- Keep identity, credentials, and machine-specific settings in the existing local Git and shell files. See the [Git guide](docs/git.md) and [platform matrix](docs/platform-matrix.md#machine-local).

## Preserve existing machines

- Get maintainer approval for user-visible or breaking changes, including changes to optional commands. Explain the effects on fresh and existing machines. Call out changes to what gets installed, upgraded, downloaded, overwritten, or removed, and when apply hooks run.
- Check `git log -p -- <path>` before removing a migration or platform exception. An ignored target and a template that renders empty can affect existing files differently. Leave cleanup of the old `~/.psmux/.tmux.conf` to the user.
- Preserve apply hook order and triggers during refactors. Renaming a `run_onchange` hook or changing its rendered content can cause it to run again on an existing machine.

## Verify and document changes

- Render affected platforms and inspect the target paths and content. For platform-specific shortcuts, check the same action on each affected platform. For apply changes, exercise fresh and existing destinations with isolated config, cache, and state. Substitute package managers when testing installers.
- Run the relevant checks in `tests/`. Run the PowerShell scripts with PowerShell 7.1 or newer. Use Windows for `tests/windows-setup.tests.ps1`, which invokes Windows PowerShell 5.1. Report skipped native checks separately.
- Keep common setup in the [README](README.md) and platform details in the [guides](docs/). Update the relevant guide when installation or usage changes. When changing the setup diagram, check that its connections match the repo and regenerate it with `python3 docs/diagrams/setup_layers.py`.
