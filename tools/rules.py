#!/usr/bin/env python3
"""One rules folder for every computer: the Mac holds the master, the others get a checked copy of it.

    tools/rules.py send <device>      on the Mac: pack the folder and send it over Tailscale, device to device
    tools/rules.py unpack             on the other computer: put the newest package in place. tools/stack.sh up does it too
    tools/rules.py status
"""
import argparse
import hashlib
import json
import lzma
import ntpath
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path, PureWindowsPath
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile


PACKAGE = "40k-core-rules-text"
MANIFEST = "manifest.json"
VERSION = ".version"
ZIP_ERRORS = (OSError, ValueError, BadZipFile, RuntimeError, KeyError, EOFError, lzma.LZMAError, zlib.error)


def folder():
    return Path(os.environ["COACH_RULES"]) if "COACH_RULES" in os.environ else Path.home() / "Downloads" / PACKAGE


def files(root):
    return (path for path in root.rglob("*") if path.is_file())


def included(name):
    return all(part not in (".DS_Store", VERSION) and ".bak" not in part for part in name.split("/"))


def copy_and_hash(source, target):
    digest = hashlib.sha256()
    while chunk := source.read(1024 * 1024):
        target.write(chunk)
        digest.update(chunk)
    return digest.hexdigest()


def pack(destination):
    root = folder()
    if not root.is_dir():
        raise ValueError(f"Rules folder is missing: {root}")
    names = sorted(path.relative_to(root).as_posix() for path in files(root)
                   if included(path.relative_to(root).as_posix()))
    if not names:
        raise ValueError(f"Rules folder is empty: {root}")
    hashes = {}
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp) / PACKAGE
        with ZipFile(archive, "w", ZIP_DEFLATED) as package:
            for name in names:
                with (root / name).open("rb") as source, package.open(name, "w", force_zip64=True) as target:
                    hashes[name] = copy_and_hash(source, target)
            made = datetime.now(timezone.utc).isoformat()
            manifest = json.dumps({"made": made, "files": hashes})
            read_manifest(manifest)
            package.writestr(MANIFEST, manifest)
        replace_file(archive, destination)


def send(device):
    executable = shutil.which("tailscale") or "/Applications/Tailscale.app/Contents/MacOS/Tailscale"
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp) / f"{PACKAGE}.zip"
        pack(archive)
        with archive.open("rb") as contents:  # on a Mac the app may not read files itself, so it gets the bytes
            return subprocess.run([executable, "file", "cp", "--name", archive.name, "-", device + ":"], stdin=contents).returncode


def made_at(value):
    if not isinstance(value, str):
        raise ValueError("expected a UTC timestamp")
    made = datetime.fromisoformat(value)
    if made.utcoffset() != timedelta(0):
        raise ValueError("expected a UTC timestamp")
    return made


def path_parts(name):
    parts = name.split("/")
    for part in parts:
        reserved = ntpath.isreserved(part) if hasattr(ntpath, "isreserved") else PureWindowsPath(part).is_reserved()
        if (part in ("", ".", "..") or part.endswith((".", " "))
                or any(char in '<>:"\\|?*' or ord(char) < 32 for char in part)
                or reserved):
            raise ValueError(f"unsafe path: {name!r}")
    if parts[0].casefold() in (MANIFEST, VERSION):
        raise ValueError(f"reserved path: {name!r}")
    return parts


def read_manifest(data):
    manifest = json.loads(data)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), dict):
        raise ValueError("invalid manifest")
    made_at(manifest.get("made"))
    paths = {}
    for name, digest in manifest["files"].items():
        parts = path_parts(name)
        for depth in range(1, len(parts) + 1):
            prefix = "/".join(parts[:depth])
            if paths.setdefault(prefix.casefold(), prefix) != prefix:
                raise ValueError(f"conflicting path: {name!r}")
            if depth < len(parts) and prefix in manifest["files"]:
                raise ValueError(f"conflicting path: {name!r}")
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"invalid hash: {name!r}")
    return manifest


def stage_package(archive, staging):
    with ZipFile(archive) as package:
        manifest = read_manifest(package.read(MANIFEST))
        names = manifest["files"]
        if not names or sorted(package.namelist()) != sorted([MANIFEST, *names]):
            raise ValueError("archive contents differ from manifest")
        for name, digest in names.items():
            if stat.S_ISLNK(package.getinfo(name).external_attr >> 16):
                raise ValueError(f"symbolic link: {name!r}")
            path = staging / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with package.open(name) as source, path.open("wb") as target:
                if copy_and_hash(source, target) != digest:
                    raise ValueError(f"hash mismatch: {name!r}")
    (staging / VERSION).write_text(json.dumps(manifest), encoding="utf-8")
    return manifest


def replace_file(source, destination):
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        pending = Path(temp.name)
        try:
            with source.open("rb") as contents:
                shutil.copyfileobj(contents, temp)
            temp.close()
            pending.replace(destination)
        finally:
            temp.close()
            pending.unlink(missing_ok=True)


def checked_path(root, name):
    path = root
    for part in path_parts(name):
        path /= part
        if path.is_symlink() or path.is_junction():
            raise ValueError(f"linked destination: {path}")
    return path


def install(root, staging, previous):
    manifest = read_manifest((staging / VERSION).read_text(encoding="utf-8"))
    current = manifest["files"]
    old = previous["files"] if previous else {}
    targets = {name: checked_path(root, name) for name in current}
    owned = {checked_path(root, name) for name in old}
    obsolete = owned - set(targets.values())
    directories = []
    changed = {}
    # Check the destination before deleting any obsolete files.
    for name, path in targets.items():
        for parent in path.parents:
            if parent == root:
                break
            if parent.is_file() and parent not in obsolete:
                raise ValueError(f"file blocks destination: {parent}")
        if path.is_dir():
            pending = [path]
            while pending:
                directory = pending.pop()
                directories.append(directory)
                for child in directory.iterdir():
                    checked_path(root, child.relative_to(root).as_posix())
                    if child.is_dir():
                        pending.append(child)
                    elif child not in obsolete:
                        raise ValueError(f"local file blocks destination: {child}")
        if path.is_file():
            with path.open("rb") as source:
                digest = hashlib.file_digest(source, "sha256").hexdigest()
            if digest == current[name]:
                if path not in owned:
                    del current[name]
                continue
            if previous and path not in owned:
                raise ValueError(f"local file blocks destination: {path}")
        changed[name] = path
    for path in obsolete:
        if path.is_file():
            path.unlink()
    for directory in reversed(directories):
        directory.rmdir()
    for name, path in changed.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        replace_file(staging / name, path)
    (staging / VERSION).write_text(json.dumps(manifest), encoding="utf-8")
    replace_file(staging / VERSION, root / VERSION)


def version(root):
    marker = root / VERSION
    if marker.is_symlink() or marker.is_junction():
        raise ValueError(f"linked version file: {marker}")
    return read_manifest(marker.read_text(encoding="utf-8")) if marker.exists() else None


def packages():
    candidates = []
    for path in (Path.home() / "Downloads").glob(f"{PACKAGE}*.zip"):
        try:
            with ZipFile(path) as package:
                manifest = read_manifest(package.read(MANIFEST))
            candidates.append((made_at(manifest["made"]), path))
        except ZIP_ERRORS as error:
            print(f"Ignoring {path.name}: {error}", file=sys.stderr)
    return sorted(candidates, reverse=True)


def unpack(replace):
    root = folder()
    candidates = packages()
    if not candidates:
        print("No rules package found.")
        return
    for _, archive in candidates:
        with tempfile.TemporaryDirectory() as temp:
            staging = Path(temp)
            try:
                manifest = stage_package(archive, staging)
            except ZIP_ERRORS as error:
                print(f"Ignoring {archive.name}: {error}", file=sys.stderr)
                continue
            previous = version(root)
            if previous and made_at(previous["made"]) >= made_at(manifest["made"]):
                return
            if not previous and not replace and next(files(root), None) is not None:
                raise ValueError(f"Rules folder has files and no {VERSION}: {root}. Use --replace to proceed.")
            install(root, staging, previous)
            return


def status():
    root = folder()
    current = version(root)
    print(root)
    print(f"Files: {sum(included(path.relative_to(root).as_posix()) for path in files(root))}")
    print(f"Made: {current['made'] if current else 'none'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("pack").add_argument("archive", type=Path)
    commands.add_parser("send").add_argument("device")
    commands.add_parser("unpack").add_argument("--replace", action="store_true")
    commands.add_parser("status")
    args = parser.parse_args()
    try:
        if args.command == "pack":
            pack(args.archive)
        elif args.command == "send":
            return send(args.device)
        elif args.command == "unpack":
            unpack(args.replace)
        else:
            status()
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
