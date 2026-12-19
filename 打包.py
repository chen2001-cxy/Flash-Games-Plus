"""在项目根目录执行 python 打包.py。仅收录明确登记的运行文件。"""
import argparse
import json
import re
import os
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true", help="仅检查清单格式，无需游戏文件")
args = parser.parse_args()
games = json.loads((root / "games.json").read_text(encoding="utf-8-sig"))
if not isinstance(games, list) or not games:
    raise ValueError("games.json 应为非空数组")


def valid_path(path):
    return isinstance(path, str) and all(
        part and not part.endswith((" ", ".")) and not re.search(r'[<>:"\\|?*\x00-\x1f]', part)
        for part in path.split("/")
    )


items = ["游戏大厅.bat", "launcher.ps1", "games.json", "先读我.txt"]
names = set()
for game in games:
    for key in ("name", "tag", "color", "desc", "tip", "entry"):
        if not isinstance(game.get(key), str) or not game[key].strip():
            raise ValueError(f"游戏条目缺少有效的 {key}")
    folder = game["name"]
    if not valid_path(folder) or "/" in folder or folder.casefold() in names:
        raise ValueError(folder)
    names.add(folder.casefold())
    if not re.fullmatch("#[0-9a-fA-F]{6}", game["color"]):
        raise ValueError(f"{folder} 的颜色格式应为 #RRGGBB")
    if not game["entry"].lower().endswith(".swf") or not isinstance(game.get("files"), list):
        raise ValueError(f"{folder} 需要 SWF 入口和 files 数组")
    for file in [game["entry"], *game["files"]]:
        if not valid_path(file) or not file.lower().endswith((".swf", ".xml")):
            raise ValueError(file)
        items.append(f"{folder}/{file}")
    if "work" in game:
        work = game["work"]
        if not valid_path(work) or not any(p.startswith(work + "/") for p in [game["entry"], *game["files"]]):
            raise ValueError(f"{folder} 的工作目录需包含已登记的文件")
if len(set(i.casefold() for i in items)) != len(items):
    raise ValueError("清单中有重复文件")
if args.check:
    print(f"OK: {len(games)} games, {len(items) - 4} runtime files")
    raise SystemExit(0)
for name in items:
    path = root / name
    if path.resolve(strict=True) != path or not path.is_file() or not path.stat().st_size:
        raise ValueError(name)
    if path.suffix.lower() == ".swf":
        with path.open("rb") as f:
            if f.read(3) not in (b"FWS", b"CWS", b"ZWS"):
                raise ValueError(f"SWF 文件头异常 {name}")

out = root / "dist"
out.mkdir(exist_ok=True)
target = out / "经典Flash游戏厅-0.1-不含播放器.zip"
with tempfile.TemporaryDirectory(dir=out) as tmp:
    archive = Path(tmp) / target.name
    with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=6) as z:
        for name in items:
            z.write(root / name, "经典Flash游戏厅/" + name)
    with ZipFile(archive) as z:
        bad = z.testzip()
        if bad:
            raise ValueError(bad)
    os.replace(archive, target)
print(f"{target}  {len(items)} 个文件  {target.stat().st_size / 1048576:.1f} MiB")
