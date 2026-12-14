#!/usr/bin/env python3
"""Create a source-only ZIP without Git, build products or local configuration."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def main():
    root = Path(__file__).resolve().parents[1]
    files = [root/name for name in (
        ".gitattributes", ".gitignore", "CMakeLists.txt", "gamma.cc", "README.md",
        "TASK.md", "launch_commands.txt", "requirements.txt", "env.local.sh.example",
        "setup_env.sh", "build.sh", "run.sh", "run_all.sh",
        "analysis/analyze.py", "tools/package_source.py",
    )]
    for folder, pattern in (("src","*.cc"),("include","*.hh"),("macros","*.mac")):
        files.extend(sorted((root/folder).glob(pattern)))
    for path in files:
        if not path.is_file():
            raise SystemExit(f"Missing source file: {path}")
    target = root/"dist/GammaSpectrometry-source.zip"
    target.parent.mkdir(exist_ok=True)
    temporary = target.with_suffix(".zip.tmp")
    with ZipFile(temporary,"w",ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.writestr("GammaSpectrometry/"+path.relative_to(root).as_posix(),
                             path.read_bytes().replace(b"\r\n",b"\n"))
    temporary.replace(target)
    print(f"Готово: {target} ({len(files)} файлов)")


if __name__ == "__main__":
    main()
