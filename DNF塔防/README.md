# DNF 塔防

用独立播放器打开 `start.swf`。请保留 xml 目录中的 Common.xml、Enemy.xml 和 Tower.xml。

按 F2 或点击成绩记录查看本机榜单。普通和困难各保留十条记录，通关后记住困难模式解锁状态。战斗中途无法恢复进度。[计分规则和来源](使用说明.txt)

## 修改玩法和成绩

初始生命、资金和路线见 [Common.xml](xml/Common.xml)，敌人和塔的配置分别在 [Enemy.xml](xml/Enemy.xml) 和 [Tower.xml](xml/Tower.xml)。编辑时保留文件声明的编码。

[Launcher.as](src/Launcher.as) 管理加载、成绩和本机存储。重新编译需要匹配的原始输入及 ActionScript 3 编译环境。编译时依赖本地 .tools 目录下的代码.swf 和素材.swf，仓库只保留正式运行版和开发脚本。测试时分别检查出怪、建塔、失败计分、通关解锁与重启后的排行榜。
