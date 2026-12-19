# 星猫大富翁

用独立播放器打开 `游戏文件/play.swf`。同目录需保留 files.xml 和 star1.swf 到 star12.swf。

新开局按 1–4 选择基础、普通、困难或挑战，分数加成依次为 0%、5%、10%、15%。F6 切换解锁方式。对局中 F2 在 1、2、4、8 倍移动速度间循环，F4 打开或关闭通关榜，F5 翻页。

只剩一名人类和两名 AI 且已有玩家被淘汰时，人类可以接受双 AI 联盟挑战。旧档缺少难度时按最高难度读取，读档后榜单用时重新计算。

## 修改增强功能

[增强.as](增强/增强.as) 包含 AI、联盟、榜单和快捷键逻辑。[修复文字.py](修复文字.py) 使用 fontTools 和本机字体处理动态文字。直接修改运行版可能覆盖已有增强。

重建需要另备匹配的原始主文件和 JPEXS 编译用的 donor.swf。先在本目录运行 `python 修复文字.py 原始文件/play.swf text-only.swf`。将增强.as 复制到 `增强/构建/scripts/frame_1/DoAction.as`，用 JPEXS 的 importScript 把 scripts 目录导入 donor.swf，生成 `增强/构建/compiled.swf`。随后运行以下命令。

```powershell
python 增强/合并.py --source text-only.swf --output 游戏文件/test.swf
```

用播放器打开 test.swf，确认中文、选角、出牌和读档后再更新 play.swf。合并脚本针对当前版本根时间轴第六帧。原始文件和构建中间件未随仓库提供。
