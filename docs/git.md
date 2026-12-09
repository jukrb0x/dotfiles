# Git config

The managed `~/.gitconfig` stores Git behavior and aliases only. It does not
store names, emails, signing keys, company paths, or account-specific settings.

On macOS and Linux, Git uses the Homebrew-installed GitHub CLI (`gh`) as the
credential helper for GitHub and Gist. macOS uses `/opt/homebrew/bin/gh`; Linux
uses `/home/linuxbrew/.linuxbrew/bin/gh`. Authentication stays local to `gh`.

## Set an identity

Put your default identity in `~/.gitconfig.local`. The managed `~/.gitconfig`
includes this file. It stays on your machine.

```gitconfig
[user]
    name = Your Name
    email = you@example.com
```

## Use a work identity by directory

To keep personal and work identities in separate files, load the personal file
first and add a work override. For example, put this in `~/.gitconfig.local`
on macOS or Linux.

```gitconfig
[include]
    path = ~/.gitconfig.personal

[includeIf "gitdir:~/work/"]
    path = ~/.gitconfig.work

[includeIf "gitdir:~/dev/work/"]
    path = ~/.gitconfig.work
```

For a Windows work directory, use an absolute path such as
`[includeIf "gitdir/i:C:/path/to/work/"]` with `path = ~/.gitconfig.work`.

Add a `[user]` section with the corresponding name and email to each included
file. The work identity applies to repositories under the listed directories.
Other repositories use your personal identity. Keep the include rules and
identity files local. If you already use different file names, keep the paths
in your existing include rules.

## Verify the active identity

Run these commands inside a personal repository and a work repository.

```shell
git config --show-origin --get user.name
git config --show-origin --get user.email
```

Repository-specific settings in `.git/config` can override these values. Use
the output to confirm the source file. Remote authentication uses your SSH
keys or credential helper.
