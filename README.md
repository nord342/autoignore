# autoignore

> Auto-generate a `.gitignore` for any project. Run one command in your project root and get a complete, deduplicated `.gitignore` covering every language/framework it detects, plus your OS and editor.

**Pure Python 3.8+ stdlib. Zero dependencies. Single file.**

---

## Install

```bash
git clone https://github.com/nord342/autoignore.git
cd autoignore
chmod +x autoignore.py
# optional: symlink onto your PATH
ln -s "$(pwd)/autoignore.py" /usr/local/bin/autoignore
```

---

## Usage

```bash
# print generated .gitignore to stdout
autoignore

# write it to .gitignore in cwd
autoignore --write

# just show what was detected, don't generate
autoignore --detect

# list all available templates
autoignore --list

# analyze a different directory
autoignore --path ~/projects/some-app --write

# force-include a template even if not detected
autoignore --include terraform --write

# skip a template even if detected
autoignore --exclude jetbrains --write

# include macOS + Windows + Linux (default: only your OS)
autoignore --all-os --write

# overwrite an existing .gitignore
autoignore --write --force
```

---

## Example

In a project containing `package.json`, `requirements.txt`, and `Dockerfile`:

```bash
$ autoignore --detect
Detected in /Users/jane/projects/api:
  - docker
  - node
  - python

$ autoignore --write
wrote /Users/jane/projects/api/.gitignore (148 lines)
```

The generated file is sectioned with headers (`# === python ===`), globally deduplicated across sections, deterministic (same inputs → same output), and limited to your current OS by default.

---

## Detection

`autoignore` walks the first level of your project (and a shallow second level of `src/`, `app/`, `lib/`, `ios/`, `android/`) looking for these signals:

| Template | Signals |
|---|---|
| **python** | `*.py`, `requirements.txt`, `pyproject.toml`, `setup.py`, `Pipfile`, `__pycache__/`, `.venv/` |
| **node** | `package.json`, `*.lock`, `*.ts`, `*.tsx`, `node_modules/` |
| **go** | `go.mod`, `go.sum`, `*.go` |
| **rust** | `Cargo.toml`, `*.rs`, `target/` |
| **ruby** | `Gemfile`, `*.rb`, `*.gemspec` |
| **java** | `pom.xml`, `build.gradle`, `*.java`, `*.kt`, `.gradle/` |
| **dotnet** | `*.csproj`, `*.sln`, `*.cs` |
| **swift** | `Package.swift`, `*.xcodeproj`, `*.swift` |
| **flutter** | `pubspec.yaml`, `*.dart`, `.dart_tool/` |
| **elixir** | `mix.exs`, `*.ex`, `_build/` |
| **php** | `composer.json`, `*.php`, `vendor/` |
| **docker** | `Dockerfile`, `docker-compose.yml` |
| **terraform** | `*.tf`, `*.tfvars` |

Plus always-on extras (unless `--no-extras`): your OS (`macos`/`windows`/`linux`), editor templates (`vscode`, `jetbrains`, `vim`), and `.env*` files.

---

## All templates

`autoignore --list` shows everything available:

`python`, `node`, `go`, `rust`, `ruby`, `java`, `dotnet`, `swift`, `flutter`, `elixir`, `php`, `docker`, `terraform`, `macos`, `windows`, `linux`, `vscode`, `jetbrains`, `vim`, `emacs`, `sublime`, `env`

You can always force-add any of these with `--include NAME`.

---

## All flags

| Flag | What it does |
|---|---|
| *(none)* | Print generated .gitignore to stdout |
| `--write` | Write to `.gitignore` in `--path` |
| `--force` | With `--write`, overwrite an existing .gitignore |
| `--detect` | Show detected templates and exit |
| `--list` | List all available templates and exit |
| `--include NAME` | Force-include a template (can repeat) |
| `--exclude NAME` | Skip a template even if detected (can repeat) |
| `--no-extras` | Skip OS/editor templates |
| `--all-os` | Include macOS + Windows + Linux (default: only current OS) |
| `--path PATH` | Analyze a different directory (default: cwd) |

Exit codes: `0` = success, `1` = `.gitignore` already exists (without `--force`), `2` = invalid path.

---

## Why?

Because the standard moves are clunky:

- **`gitignore.io`** — needs a browser, needs you to know the template names by heart, isn't deterministic if a maintainer updates a template.
- **GitHub's gitignore picker** — only fires when you create a repo, can't be re-run later, lets you pick one template.
- **Copy-pasting from old projects** — accumulates cruft and forgets sections.

`autoignore` solves this in one offline command, knows what your project actually is from the files in front of it, and produces the same output every time so it's CI-friendly.

---

## Privacy

`autoignore` runs entirely locally. It reads filenames in the directory you point it at — never the contents — and never makes a network request.

---

## License

MIT — see [LICENSE](LICENSE).
