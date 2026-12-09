# Working on these dotfiles

## Keep the experience consistent

- Start with shared configuration. Put a necessary platform difference in the template, manifest, or integration that needs it. Keep common commands, shortcuts, and workflows consistent where the tools support them.
- Yazi uses one config with `YAZI_CONFIG_HOME` set on Windows. tmux, PSMUX, and RMUX have native configs that should feel familiar when you switch between them.

## Choose where the change belongs

- `home/` is the chezmoi source directory. Use `home/.chezmoiignore.tmpl` and the OS conditions in templates to control what each platform receives.
- Keep `bootstrap/` focused on getting chezmoi ready. Keep the packages that managed configs need in the existing required manifests under `packages/`. Put optional apps, fonts, language runtimes, and LunarVim installation behind explicit commands in `scripts/`.
- Use the platform's existing package manager and manifest format.
- Add automation for a concrete workflow. Reuse the existing installers and keep each optional installer callable on its own.
- Keep identity, credentials, and machine-specific overrides in the existing local Git and shell files. See [Git configuration](docs/git.md) and [the platform matrix](docs/platform-matrix.md).

## Preserve existing machines

- Get the maintainer's approval before adding user-visible behavior or making a breaking change. This includes changes to optional commands. Explain the tradeoffs for fresh and existing machines. Call out changes to what commands install, upgrade, download, overwrite, or delete, and to when apply hooks run.
- Check `git log -p -- <path>` when a migration or platform exception looks redundant. For example, cleanup of the legacy `~/.psmux/.tmux.conf` is manual. An ignored target and a template that renders empty can have different effects on an existing file.
- Preserve the order and trigger of apply hooks during refactors. A change to a `run_onchange` hook's name or rendered content can make it run on an already configured machine.

## Verify changes

- Render the affected platforms and inspect the resulting paths and contents. When a shortcut or workflow has platform-specific implementations, check the same action on the affected platforms. For changes to apply behavior, test a fresh destination and one with existing files and hook state. Give the test its own destination, config, cache, and state file. Use fixture data or substitute package managers for installers.
- From the repo root, run the relevant scripts in `tests/` with PowerShell 7.1 or newer. Template tests use the configured chezmoi source. Check it with `chezmoi source-path` and use a chezmoi version that supports `--override-data`. For example, run `pwsh -NoProfile -File ./tests/tmux-config.tests.ps1` for tmux changes.
- For Windows bootstrap compatibility, run `tests/windows-setup.tests.ps1` on Windows. It invokes Windows PowerShell 5.1. When a test skips a native app check, report that separately from the checks that ran.
- Keep common setup commands in the README and platform details in the relevant guide under `docs/`. Link to the existing instructions when a task crosses platforms. Update the documentation when you change how a feature is installed or used.

## README architecture figure

| Rule | Enforcement |
| --- | --- |
| Embed the canonical setup diagram in the README. Edit `docs/diagrams/setup_layers.py` and regenerate the SVG. | `python3 docs/diagrams/setup_layers.py --check` catches a missing embed or a stale SVG locally and in the README diagram workflow. |
| Show where shared configuration and platform settings come together, what apply produces, and which actions run on their own. | Review each connection against the repository when the diagram changes. |
