# Flash Games Plus

[简体中文](README.md) · **English**

Play three classic Flash games offline on Windows. The collection restores Chinese text, opening scenes, and local saves, and adds features such as AI challenges and leaderboards. Launch all three games from one window or open their SWF files individually.

**The launcher and games are in Chinese.** This guide keeps the original filenames and pairs the Chinese controls with their English meanings.

| Game | What's included | Quick tip |
| --- | --- | --- |
| [星猫大富翁](星猫大富翁/README.md) · Star Cat board game | Restored Chinese text, four AI difficulty levels, a challenge against two allied AI players, and a local leaderboard | Press F2 to change movement speed and F4 to view the leaderboard. |
| [新传动勇士终极版](新传动勇士终极版/README.md) · Action RPG | Class-specific opening comics and four local save slots you can name | In the main town, click the statue marked **保存游戏** (Save Game). |
| [DNF 塔防](DNF塔防/README.md) · DNF Tower Defense | Separate Normal and Hard leaderboards. Hard mode stays unlocked after you clear the game. | Press F2 to view scores. |

## Play on Windows

1. **[Download the Windows game pack v0.2 (84.9 MiB)](https://github.com/chen2001-cxy/Flash-Games-Plus/releases/download/v0.2/Flash-Games-Plus-v0.2-Windows.zip)**. Right-click the ZIP, choose **Extract All**, then open the `经典Flash游戏厅` folder. You don't need Python or a compiler.
2. **Get a standalone Flash player.** One copy works for all three games. The pack doesn't include it. If you already have a player that opens SWF files directly, skip this step. Otherwise, visit the [Flash Player download page](https://www.flash.cn/support/debug-downloads). Under **Windows**, select **下载Flash Player独立播放器** (Download Flash Player standalone player). The page title mentions debugging. Skip entries labeled **内容调试器** (content debugger) and browser plug-ins.
3. **Open `游戏大厅.exe`** (Game Launcher). If you placed `FlashPlayer34_SA.exe` beside it as shown below, click **开始游戏** (Start Game) next to a title. If you see **选择播放器** (Choose Player), click it and select the standalone player executable. The game starts immediately, and the launcher remembers your choice until you close it.

```text
经典Flash游戏厅/
├── 游戏大厅.exe
├── FlashPlayer34_SA.exe    ← Add one copy here for automatic detection
├── games.json
├── 星猫大富翁/
├── 新传动勇士终极版/
└── DNF塔防/
```

If Windows hides file extensions, check that the player filename doesn't end in `.exe.exe`. Saves, settings, and scores are stored locally. Back them up before moving the folder or switching computers.

## Troubleshooting

- **查看缺项 (Show missing files)** — Click the button to see the missing path. Extract the entire ZIP and keep the XML files and supporting SWFs in their original folders.
- **The launcher won't open or the player shows a blank window** — In the standalone player, choose **File → Open** (文件 → 打开) and select the matching file below.

| Game | Path inside the extracted folder |
| --- | --- |
| Star Cat | `星猫大富翁/游戏文件/play.swf` |
| Action RPG | `新传动勇士终极版/游戏文件/game-save-fixed.swf` |
| DNF Tower Defense | `DNF塔防/start.swf` |

All three games reached their main menus through the launcher on Windows with standalone Flash Player 34.0.0.384. The version available for download may differ.

## Development and feedback

- The [extension guide](CONTRIBUTING.md) covers adding games, extending features, validating the catalog, and building a player ZIP. The guide and individual game notes are in Chinese.
- The [launcher](Lobby.cs) and [packaging script](打包.py) share [games.json](games.json). Each game folder contains its own enhancement code and build notes.
- See [player notes and sources](先读我.txt) for shortcuts, save limitations, and known sources. When [reporting an issue](https://github.com/chen2001-cxy/Flash-Games-Plus/issues), include the game, player version, steps to reproduce, and what happened.

This is an unofficial collection. The original games, assets, and fonts belong to their respective owners. Some sources and redistribution permissions remain unverified. The repository excludes personal saves, Flash Player, third-party development tools, and the complete original game projects.
