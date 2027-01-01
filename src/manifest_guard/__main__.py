import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_files(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("root must be a real directory")
    results = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        for name in dirs + files:
            p = Path(base) / name
            if p.is_symlink():
                raise ValueError("symlink forbidden: " + str(p))
        for name in files:
            p = Path(base) / name
            rel = p.relative_to(root).as_posix()
            results[rel] = digest(p)
    return dict(sorted(results.items()))

def validate_manifest(obj):
    if not isinstance(obj, dict) or obj.get("version") != 1 or not isinstance(obj.get("files"), dict):
        raise ValueError("invalid manifest")
    for name, value in obj["files"].items():
        p = PurePosixPath(name)
        if (not name or "\\" in name or p.is_absolute() or ".." in p.parts
            or "." in p.parts or str(p) != name or not isinstance(value, str)
            or len(value) != 64 or any(c not in "0123456789abcdef" for c in value)):
            raise ValueError("unsafe manifest entry")
    return obj["files"]

def create(root, manifest):
    if manifest.exists():
        raise ValueError("manifest already exists")
    if root.resolve() == manifest.resolve() or root.resolve() in manifest.resolve().parents:
        raise ValueError("manifest must be outside inventory directory")
    files = safe_files(root)
    with manifest.open("x", encoding="utf-8") as f:
        json.dump({"version": 1, "algorithm": "sha256", "files": files}, f, indent=2)
        f.write("\n")
    return len(files)

def verify(root, manifest, strict=False):
    obj = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    expected = validate_manifest(obj)
    actual = safe_files(root)
    missing = sorted(set(expected) - set(actual))
    changed = sorted(k for k in set(expected) & set(actual) if expected[k] != actual[k])
    unexpected = sorted(set(actual) - set(expected)) if strict else []
    return {"status": "PASS" if not (missing or changed or unexpected) else "FAIL",
            "missing": missing, "changed": changed, "unexpected": unexpected,
            "checked": len(expected)}

def unique_pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate JSON key: " + k)
        out[k] = v
    return out

def main():
    parser = argparse.ArgumentParser(description="Offline SHA-256 manifest checker")
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("create", "verify"):
        p = sub.add_parser(cmd)
        p.add_argument("directory", type=Path)
        p.add_argument("manifest", type=Path)
        if cmd == "verify":
            p.add_argument("--strict", action="store_true")
            p.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "create":
            print(json.dumps({"created": create(args.directory, args.manifest)}))
            return 0
        result = verify(args.directory, args.manifest, args.strict)
        if args.report:
            args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result))
        return 0 if result["status"] == "PASS" else 1
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "ERROR", "message": str(exc)}))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
