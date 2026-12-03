import argparse
import shutil
import subprocess
import sys

from trujaman import __version__, dictionary, installer, syntax
from trujaman.daemon import serve
from trujaman.engine import ModelMissingError, install_model, installed_pairs
from trujaman.engine.models import fetch_index
from trujaman.paths import extension_dir, models_dir

PAIRS = [("en", "es"), ("es", "en")]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="trujaman", description=__doc__)
    parser.add_argument("--version", action="version", version=f"trujaman {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("install", help="install the GNOME extension, fonts and models")
    install.add_argument("--skip-models", action="store_true", help="do not download models")
    install.add_argument(
        "--syntax", action="store_true", help="also install spaCy and the English sentence parser"
    )
    install.add_argument(
        "--dictionary", action="store_true", help="also install the offline WordNet dictionary"
    )
    commands.add_parser("uninstall", help="remove the extension and fonts (models stay)")
    models = commands.add_parser("models", help="list or download translation models")
    models.add_argument("--install", action="store_true", help="download the en/es models")
    commands.add_parser("doctor", help="check the installation")
    commands.add_parser("daemon", help="run the translation daemon (used by the extension)")
    return parser


def download_models() -> None:
    missing = [pair for pair in PAIRS if pair not in installed_pairs()]
    if not missing:
        return
    index = fetch_index()
    for source, target in missing:
        print(f"downloading {source} -> {target} ...")
        print(f"  {install_model(source, target, index)}")


def command_install(skip_models: bool, with_syntax: bool, with_dictionary: bool) -> int:
    print(f"extension: {installer.install_extension()}")
    print(f"fonts:     {installer.install_fonts()}")
    if not skip_models:
        download_models()
    if with_syntax:
        syntax.install()
    if with_dictionary:
        dictionary.install()
    if installer.enable_extension():
        print("enable requested. Log out and back in if the icon does not show up.")
    else:
        print("Log out and back in, then run: gnome-extensions enable trujaman@egar")
    return 0


def command_models(install: bool) -> int:
    if install:
        download_models()
    pairs = installed_pairs()
    print(f"models dir: {models_dir()}")
    print("installed: " + (", ".join(f"{s}->{t}" for s, t in pairs) or "none"))
    return 0


def command_doctor() -> int:
    pairs = installed_pairs()
    shell = shutil.which("gnome-shell")
    version = (
        subprocess.run([shell, "--version"], capture_output=True, text=True, check=False).stdout
        if shell
        else "not found"
    )
    checks = [
        ("python", sys.version.split()[0], True),
        ("gnome-shell", version.strip(), shell is not None),
        (
            "glib-compile-schemas",
            shutil.which("glib-compile-schemas") or "missing",
            bool(shutil.which("glib-compile-schemas")),
        ),
        ("extension", str(extension_dir()), (extension_dir() / "metadata.json").is_file()),
        ("models", ", ".join(f"{s}->{t}" for s, t in pairs) or "none", len(pairs) == len(PAIRS)),
    ]
    for name, value, ok in checks:
        print(f"{'ok ' if ok else 'FIX'} {name}: {value}")
    parser = syntax.MODEL if syntax.available() else "not installed (trujaman install --syntax)"
    print(f"opt syntax: {parser}")
    wordnet = dictionary.wordnet_dir() if dictionary.available() else "not installed"
    print(
        f"opt dictionary: {wordnet}{'' if dictionary.available() else ' (trujaman install --dictionary)'}"
    )
    return 0 if all(ok for _, _, ok in checks) else 1


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "daemon":
            serve()
            return 0
        if args.command == "install":
            return command_install(args.skip_models, args.syntax, args.dictionary)
        if args.command == "uninstall":
            for folder in installer.uninstall():
                print(f"removed {folder}")
            return 0
        if args.command == "models":
            return command_models(args.install)
        return command_doctor()
    except (
        installer.InstallError,
        ModelMissingError,
        OSError,
        ValueError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
