#!/usr/bin/env python3
"""Manage the rules library in Azure Blob Storage.

    tools/rules.py list [prefix]
    tools/rules.py cat <name>
    tools/rules.py put <file> <name> [--over <version>]
    tools/rules.py check [--save]
"""
import argparse
import json
import ntpath
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PureWindowsPath

if __package__:
    from .rules_header import read_header
else:
    from rules_header import read_header


CONTAINER = "library"
STATUSES = ("complete", "cut off", "unverified")
SKIP_DIRS = ("archive", "army-lists")


class AzError(Exception):
    pass


def account_name():
    if account := os.environ.get("COACH_LIBRARY", "").strip():
        return account
    settings = Path.home() / ".config" / "warhammer-coach" / "library.json"
    try:
        data = json.loads(settings.read_text(encoding="utf-8"))
        account = data.get("account", "").strip() if isinstance(data, dict) else ""
    except (OSError, ValueError):
        account = ""
    if not account:
        raise ValueError(f"Set COACH_LIBRARY or add an account to {settings}.")
    return account


def az(verb, args):
    executable = shutil.which("az")
    if not executable:
        raise ValueError("Install the Azure CLI and sign in with 'az login'.")
    command = [
        executable, "storage", "blob", verb, *args,
        "--account-name", account_name(), "--auth-mode", "login", "--only-show-errors",
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        if "az login" in message:
            raise ValueError("Sign in to Azure first by running 'az login'.")
        raise AzError(message or f"Azure CLI failed with exit code {result.returncode}.")
    return result.stdout


def path_parts(name):
    parts = name.split("/")
    for part in parts:
        reserved = ntpath.isreserved(part) if hasattr(ntpath, "isreserved") else PureWindowsPath(part).is_reserved()
        if (part in ("", ".", "..") or part.endswith((".", " "))
                or any(char in '<>:"\\|?*' or ord(char) < 32 for char in part)
                or reserved):
            raise ValueError(f"Unsafe blob name: {name!r}.")
    return parts


def list_blobs(prefix=""):
    args = ["--container-name", CONTAINER, "--num-results", "*"]
    if prefix:
        args.extend(["--prefix", prefix])
    return json.loads(az("list", args) or "[]")


def cat_blob(name):
    path_parts(name)
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / Path(name).name
        try:
            az("download", ["--container-name", CONTAINER, "--name", name, "--file", str(target)])
        except AzError as error:
            if "BlobNotFound" in str(error):
                raise ValueError(f"No such file in the library: {name}.") from error
            raise ValueError(str(error)) from error
        sys.stdout.write(target.read_text(encoding="utf-8"))


def put_blob(source, name, over=None):
    path_parts(name)
    if not source.is_file():
        raise ValueError(f"File not found: {source}.")
    args = ["--container-name", CONTAINER, "--name", name, "--file", str(source)]
    if over is not None:
        args.extend(["--overwrite", "--if-match", over])
    else:
        args.extend(["--if-none-match", "*"])
    try:
        az("upload", args)
    except AzError as error:
        text = str(error)
        if "BlobAlreadyExists" in text:
            raise ValueError(f"{name} already exists; pass --over <version> to replace it.") from error
        if "ConditionNotMet" in text:
            raise ValueError(f"{name} changed since you read it; fetch it again before uploading.") from error
        raise ValueError(text) from error


def check_text(name, content):
    header, _ = read_header(content)
    if not header:
        return [f"{name}: missing header."], "", []
    problems = []
    if header.get("edition") != "11":
        problems.append(f"{name}: edition must be 11.")
    if not header.get("source"):
        problems.append(f"{name}: missing source.")
    if not header.get("read"):
        problems.append(f"{name}: missing read.")
    status = header.get("status", "")
    if status not in STATUSES:
        problems.append(f"{name}: invalid status {status!r}.")
    photos = [item.strip() for item in header.get("photos", "").split(",") if item.strip()]
    return problems, status, photos


def build_register(rows, incomplete):
    lines = ["| Photo | Text | Status |", "| --- | --- | --- |"]
    for photo, name, status in rows:
        lines.append(f"| {photo} | {name} | {status} |")
    if incomplete:
        lines.extend(["", "## Incomplete", ""])
        for name, status in incomplete:
            lines.append(f"- {name} ({status})")
    return "\n".join(lines) + "\n"


def is_rules_text(name):
    if name == "register.md" or Path(name).suffix.lower() not in (".md", ".txt"):
        return False
    return not any(part in SKIP_DIRS for part in name.split("/"))


def check_library(save=False):
    blobs = list_blobs()
    photos = {Path(b["name"]).stem: b["name"] for b in blobs if b["name"].startswith("photos/")}
    register_etag = next((b["properties"]["etag"] for b in blobs if b["name"] == "register.md"), None)
    text_names = sorted(b["name"] for b in blobs if is_rules_text(b["name"]))

    problems = []
    rows = []
    incomplete = []
    referenced = set()

    with tempfile.TemporaryDirectory() as temp:
        def fetch(pattern):
            az("download-batch", ["--source", CONTAINER, "--destination", temp, "--pattern", pattern])

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(fetch, "*.md"), pool.submit(fetch, "*.txt")]
            for future in futures:
                future.result()

        for name in text_names:
            content = (Path(temp) / name).read_text(encoding="utf-8")
            file_problems, status, linked = check_text(name, content)
            problems.extend(file_problems)
            if status and status != "complete":
                incomplete.append((name, status))
            for photo in linked:
                if photo not in photos:
                    problems.append(f"{name}: missing photo {photo}.")
                else:
                    referenced.add(photo)
                    rows.append((photo, name, status))

        for stem, blob_name in sorted(photos.items()):
            if stem not in referenced:
                problems.append(f"Unreferenced photo: {blob_name}.")

        if problems:
            raise ValueError("\n".join(problems))

        register = build_register(rows, incomplete)
        sys.stdout.write(register)
        if save:
            register_file = Path(temp) / "register.md"
            register_file.write_text(register, encoding="utf-8")
            put_blob(register_file, "register.md", over=register_etag)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list").add_argument("prefix", nargs="?", default="")
    commands.add_parser("cat").add_argument("name")
    put_cmd = commands.add_parser("put")
    put_cmd.add_argument("file", type=Path)
    put_cmd.add_argument("name")
    put_cmd.add_argument("--over")
    commands.add_parser("check").add_argument("--save", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "list":
            for item in list_blobs(args.prefix):
                props = item.get("properties", {})
                print(f"{item['name']}\t{props.get('contentLength', 0)}\t{props.get('etag', '')}")
        elif args.command == "cat":
            cat_blob(args.name)
        elif args.command == "put":
            put_blob(args.file, args.name, over=args.over)
        else:
            check_library(save=args.save)
    except (OSError, ValueError, AzError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # a Windows console may not know every letter
    sys.exit(main())
