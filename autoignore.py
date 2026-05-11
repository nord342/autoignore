#!/usr/bin/env python3
"""
autoignore — Auto-generate a .gitignore for any project.

Detects which languages/frameworks are present in the current directory
(Python, Node, Go, Rust, Ruby, Java, .NET, Swift, Flutter) and merges
the right templates with OS + editor patterns. Single Python file, zero
dependencies.

Usage:
    autoignore.py                  # print generated .gitignore to stdout
    autoignore.py --write          # write to .gitignore in cwd
    autoignore.py --detect         # just show what was detected, don't generate
    autoignore.py --list           # list all available templates
    autoignore.py --include NAME   # force-include a template by name
    autoignore.py --exclude NAME   # skip a template
    autoignore.py --path PATH      # analyze a different directory
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


# ---------- bundled templates ----------

TEMPLATES: dict[str, str] = {

    # ---- LANGUAGES ----

    "python": """\
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/
.mypy_cache/
.ruff_cache/
.pyre/
.pytype/
.ipynb_checkpoints
profile_default/
ipython_config.py
.venv/
venv/
ENV/
env/
.python-version
""",

    "node": """\
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
pnpm-debug.log*
lerna-debug.log*
.npm
.eslintcache
.parcel-cache
.next/
.nuxt/
.svelte-kit/
.turbo/
.cache/
.vercel/
.netlify/
dist/
build/
out/
coverage/
.nyc_output/
*.tsbuildinfo
.pnp.*
""",

    "go": """\
*.exe
*.exe~
*.dll
*.so
*.dylib
*.test
*.out
go.work.sum
vendor/
bin/
""",

    "rust": """\
target/
**/*.rs.bk
Cargo.lock
*.pdb
""",

    "ruby": """\
*.gem
*.rbc
/.config
/coverage/
/InstalledFiles
/pkg/
/spec/reports/
/spec/examples.txt
/test/tmp/
/test/version_tmp/
/tmp/
.bundle/
vendor/bundle
lib/bundler/man/
.rvmrc
.ruby-version
.ruby-gemset
""",

    "java": """\
*.class
*.log
*.ctxt
.mtj.tmp/
*.jar
*.war
*.nar
*.ear
*.zip
*.tar.gz
*.rar
hs_err_pid*
replay_pid*
target/
build/
.gradle/
""",

    "dotnet": """\
bin/
obj/
*.user
*.suo
*.userosscache
*.sln.docstates
*.userprefs
[Dd]ebug/
[Rr]elease/
x64/
x86/
[Ww][Ii][Nn]32/
[Aa][Rr][Mm]/
.vs/
*.tlog
*.vspscc
*.vssscc
*.pidb
*.svclog
*.scc
""",

    "swift": """\
.build/
DerivedData/
Packages/
Package.resolved
*.xcodeproj/xcuserdata/
*.xcworkspace/xcuserdata/
xcuserdata/
*.moved-aside
*.pbxuser
!default.pbxuser
*.mode1v3
!default.mode1v3
*.mode2v3
!default.mode2v3
*.perspectivev3
!default.perspectivev3
""",

    "flutter": """\
.dart_tool/
.flutter-plugins
.flutter-plugins-dependencies
.packages
.pub-cache/
.pub/
build/
**/ios/Flutter/.last_build_id
**/ios/Pods/
**/ios/.symlinks/
**/android/.gradle/
**/android/captures/
**/android/local.properties
""",

    "elixir": """\
/_build/
/cover/
/deps/
/doc/
/.fetch
erl_crash.dump
*.ez
*.beam
/config/*.secret.exs
.elixir_ls/
""",

    "php": """\
/vendor/
composer.phar
composer.lock
.phpunit.result.cache
.phpunit.cache/
""",

    # ---- OS / EDITORS / TOOLS ----

    "macos": """\
.DS_Store
.AppleDouble
.LSOverride
Icon
._*
.DocumentRevisions-V100
.fseventsd
.Spotlight-V100
.TemporaryItems
.Trashes
.VolumeIcon.icns
.com.apple.timemachine.donotpresent
""",

    "windows": """\
Thumbs.db
Thumbs.db:encryptable
ehthumbs.db
ehthumbs_vista.db
*.stackdump
[Dd]esktop.ini
$RECYCLE.BIN/
*.cab
*.msi
*.msix
*.msm
*.msp
*.lnk
""",

    "linux": """\
*~
.fuse_hidden*
.directory
.Trash-*
.nfs*
""",

    "vscode": """\
.vscode/
!.vscode/settings.json
!.vscode/tasks.json
!.vscode/launch.json
!.vscode/extensions.json
*.code-workspace
.history/
""",

    "jetbrains": """\
.idea/
*.iml
*.iws
*.ipr
out/
.idea_modules/
atlassian-ide-plugin.xml
cmake-build-*/
""",

    "vim": """\
*.swp
*.swo
*~
[._]*.s[a-w][a-z]
[._]s[a-w][a-z]
Session.vim
Sessionx.vim
.netrwhist
""",

    "emacs": """\
*~
\\#*\\#
/.emacs.desktop
/.emacs.desktop.lock
*.elc
auto-save-list
tramp
.\\#*
""",

    "sublime": """\
*.sublime-workspace
""",

    "env": """\
.env
.env.local
.env.*.local
.env.development.local
.env.test.local
.env.production.local
""",

    "docker": """\
.dockerignore.bak
docker-compose.override.yml
""",

    "terraform": """\
.terraform/
.terraform.lock.hcl
*.tfstate
*.tfstate.*
*.tfvars
crash.log
crash.*.log
""",
}


# ---------- detection ----------

# (template_name, signal_files_or_globs, signal_directories)
DETECTORS: list[tuple[str, list[str], list[str]]] = [
    ("python",    ["*.py", "requirements.txt", "pyproject.toml", "setup.py", "Pipfile"], ["__pycache__", ".venv", "venv"]),
    ("node",      ["package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "*.ts", "*.tsx", "*.jsx"], ["node_modules"]),
    ("go",        ["go.mod", "go.sum", "*.go"], []),
    ("rust",      ["Cargo.toml", "Cargo.lock", "*.rs"], ["target"]),
    ("ruby",      ["Gemfile", "Gemfile.lock", "*.rb", "*.gemspec"], []),
    ("java",      ["pom.xml", "build.gradle", "build.gradle.kts", "*.java", "*.kt"], [".gradle"]),
    ("dotnet",    ["*.csproj", "*.sln", "*.fsproj", "*.vbproj", "*.cs"], []),
    ("swift",     ["Package.swift", "*.xcodeproj", "*.swift"], ["DerivedData", ".build"]),
    ("flutter",   ["pubspec.yaml", "pubspec.lock", "*.dart"], [".dart_tool"]),
    ("elixir",    ["mix.exs", "mix.lock", "*.ex", "*.exs"], ["_build", "deps"]),
    ("php",       ["composer.json", "composer.lock", "*.php"], ["vendor"]),
    ("docker",    ["Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml"], []),
    ("terraform", ["*.tf", "*.tfvars"], [".terraform"]),
]


def glob_match(name: str, pattern: str) -> bool:
    """Lightweight fnmatch — *.ext, plain name, or directory match."""
    from fnmatch import fnmatch
    return fnmatch(name, pattern)


def detect_project(root: Path) -> set[str]:
    """Walk the first level (and a shallow second level) for signals."""
    detected: set[str] = set()
    try:
        entries = list(root.iterdir())
    except OSError:
        return detected
    file_names = {e.name for e in entries if e.is_file()}
    dir_names  = {e.name for e in entries if e.is_dir()}

    for tpl, file_signals, dir_signals in DETECTORS:
        for sig in file_signals:
            if any("*" in sig and glob_match(fn, sig) for fn in file_names):
                detected.add(tpl)
                break
            if sig in file_names:
                detected.add(tpl)
                break
        if tpl in detected:
            continue
        for d in dir_signals:
            if d in dir_names:
                detected.add(tpl)
                break

    # Shallow second-level scan (only common project subdirs)
    common = {"src", "app", "lib", "ios", "android"}
    for d in entries:
        if d.is_dir() and d.name in common:
            try:
                for sub in d.iterdir():
                    sub_name = sub.name
                    for tpl, file_signals, _ in DETECTORS:
                        if tpl in detected:
                            continue
                        for sig in file_signals:
                            if "*" in sig and glob_match(sub_name, sig):
                                detected.add(tpl)
            except OSError:
                continue
    return detected


# ---------- generation ----------

DEFAULT_EXTRAS = ["macos", "windows", "linux", "vscode", "jetbrains", "vim", "env"]


def detect_os_extras() -> list[str]:
    if sys.platform == "darwin":
        return ["macos"]
    if os.name == "nt":
        return ["windows"]
    return ["linux"]


def build_gitignore(
    detected: set[str],
    *,
    include_extras: bool = True,
    include_all_os: bool = False,
    forced_includes: list[str],
    excludes: set[str],
) -> str:
    chosen: list[str] = []

    # Languages/frameworks (sorted for deterministic output)
    for tpl in sorted(detected):
        if tpl not in excludes:
            chosen.append(tpl)

    # Forced includes
    for tpl in forced_includes:
        if tpl not in chosen and tpl not in excludes:
            if tpl in TEMPLATES:
                chosen.append(tpl)
            else:
                sys.stderr.write(f"warning: unknown template '{tpl}', skipping\n")

    # OS + editors + env
    if include_extras:
        if include_all_os:
            os_blocks = ["macos", "windows", "linux"]
        else:
            os_blocks = detect_os_extras()
        for tpl in os_blocks + ["vscode", "jetbrains", "vim", "env"]:
            if tpl not in chosen and tpl not in excludes:
                chosen.append(tpl)

    # Dedupe lines globally, keep ordered with section headers
    seen_lines: set[str] = set()
    out: list[str] = []
    out.append("# .gitignore generated by autoignore")
    out.append("# https://github.com/nord342/autoignore")
    out.append("")
    for tpl in chosen:
        block = TEMPLATES.get(tpl, "")
        unique_lines: list[str] = []
        for line in block.splitlines():
            if line.strip() and line in seen_lines:
                continue
            if line.strip():
                seen_lines.add(line)
            unique_lines.append(line)
        # Skip section if every meaningful line was a duplicate
        if not any(l.strip() and not l.startswith("#") for l in unique_lines):
            continue
        out.append(f"# === {tpl} ===")
        out.extend(unique_lines)
        if not unique_lines or unique_lines[-1].strip():
            out.append("")
    return "\n".join(out).rstrip() + "\n"


# ---------- CLI ----------

def main() -> int:
    parser = argparse.ArgumentParser(
        prog="autoignore",
        description="Auto-generate a .gitignore for any project.",
    )
    parser.add_argument("--path", default=".", help="Directory to analyze (default: cwd)")
    parser.add_argument("--write", action="store_true", help="Write result to .gitignore in --path")
    parser.add_argument("--force", action="store_true", help="Overwrite existing .gitignore")
    parser.add_argument("--detect", action="store_true", help="Show what was detected and exit")
    parser.add_argument("--list", action="store_true", help="List all available templates and exit")
    parser.add_argument("--include", action="append", default=[],
                        help="Force-include a template by name (can repeat)")
    parser.add_argument("--exclude", action="append", default=[],
                        help="Skip a template even if detected (can repeat)")
    parser.add_argument("--no-extras", action="store_true",
                        help="Skip OS/editor templates, only emit detected languages")
    parser.add_argument("--all-os", action="store_true",
                        help="Include macOS + Windows + Linux blocks (default: only current OS)")
    args = parser.parse_args()

    if args.list:
        print("Available templates:")
        for name in sorted(TEMPLATES):
            print(f"  {name}")
        return 0

    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        sys.stderr.write(f"error: not a directory: {root}\n")
        return 2

    detected = detect_project(root)

    if args.detect:
        if not detected:
            print(f"No project signals detected in {root}")
            return 0
        print(f"Detected in {root}:")
        for tpl in sorted(detected):
            print(f"  - {tpl}")
        return 0

    content = build_gitignore(
        detected,
        include_extras=not args.no_extras,
        include_all_os=args.all_os,
        forced_includes=args.include,
        excludes=set(args.exclude),
    )

    if args.write:
        dest = root / ".gitignore"
        if dest.exists() and not args.force:
            sys.stderr.write(
                f"error: {dest} already exists. Use --force to overwrite, "
                f"or omit --write to print to stdout.\n"
            )
            return 1
        dest.write_text(content, encoding="utf-8")
        print(f"wrote {dest} ({len(content.splitlines())} lines)")
        return 0

    sys.stdout.write(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
