# 魔女岛：无人毕业（Minecraft 1.21.11 / Fabric）

## 第三轮联测 · 0.16.0-alpha5

当前主分支已同步第三轮联测源码、贴图和构建工具。目标环境为 Minecraft Java 1.21.11、Fabric Loader 0.20.1 和 Java 21。玩法源码含剧透。玩家请使用房主提供的统一 PCL 包，地图仅由房主安装。仓库未附本轮联测包、音频、开发缓存及 NPC 内部手册。

## 历史版本说明

Minecraft 剧本杀 / 孤岛逃脱整合包。当前正式版本 **0.10.1**，目标环境 **Minecraft Java 1.21.11 + Fabric Loader 0.20.1**。

项目包含两部分：

- **正式包**：12 人局（7 名预备魔女 + 4 名真人工作人员 + 典狱长），含车卡、13 种固有魔法、任务台、评审/日程、结局公布与结束屋等。
- **车卡与魔法独立试玩包**（`WitchIsland-CardMagic-v0.8.1-Fabric.zip`）：只含车卡与魔法，模组自带数据包，丢进 `mods/` 就能在任意世界/服务器使用。独立试玩版不要和正式版模组同时安装。

## 0.10.1 快速入口

- [换机交接与验证记录](witch-island/新对话交接.md)
- [单人任务测试包](witch-island/dist/WitchIsland-Solo-v0.10.1-Fabric.zip) · 选预备魔女，潜行右键放大镜打开调查簿，靠近闪光点右键检查；单人包额外带少量单人演练入口。
- [正式多人包](witch-island/dist/WitchIsland-v0.10.1-Fabric.zip) · 7 名预备魔女 + 4 名工作人员 + 典狱长；任务台、委托、个人故事与毕业流程。
- 0.10.x 的改动集中在：放大镜探索（公共拾取、精确箱桶交互、进度与报告）、角色任务台（五个岗位各有日常/委托/好感三条）、个人故事与毕业封存、最终评审与签章。0.9.1 的 13 种魔法手杖、取消私人手记与全部木桶保留（见 `木桶清单.md`）。

换机先拉取 main，再按需从上述包解压 `mods/` 和 `saves/` 到实例。请保留旧世界。

## 给接手的 AI / 新电脑

开始改动前按顺序读：

1. [`witch-island/新对话交接.md`](witch-island/新对话交接.md) —— 最完整的交接（当前版本、已做内容、坑、构建与测试方法）。
2. [`witch-island/DM技能测试.md`](witch-island/DM技能测试.md) —— 主持台、机制、测试步骤。
3. [`witch-island/试玩说明.md`](witch-island/试玩说明.md) —— 玩家可见说明。
4. [`魔女岛：无人毕业-密室逃脱大纲.md`](魔女岛：无人毕业-密室逃脱大纲.md) —— 最新玩法设计（**含幕后真相，不要直接给玩家**）。

工作约定：

- 用户习惯中文交流，**每次只做一步**，做完让用户进 Minecraft 试玩，根据反馈继续改。
- **保留旧存档**；新建存档使用新版本号的名字。
- **禁止提前向玩家透露幕后真相**；玩家手册只写规则。
- 版本号规则：小修/补丁只递增最后一位（如 0.10.1 → 0.10.2）；只有真正的大阶段才动中间位，不要为小改动起新的 0.x 大版本。
- 不要提交 `witch-island/dev` 里的大体积本地缓存（见 `.gitignore`）。

## 目录结构

```text
.
├─ 魔女岛：无人毕业-密室逃脱大纲.md   # 最新玩法设计（含剧透）
├─ 魔女岛：固有魔法讨论稿.md
├─ 魔女岛：玩家车卡.md / 魔女岛：无人毕业.md
├─ 魔女岛地图/ + 魔女岛地图.zip      # 地图设计图、坐标 HTML
├─ 旧稿存档/
└─ witch-island/
   ├─ 新对话交接.md                   # ★ 先从这读
   ├─ build.py / build_trial.py       # 生成数字数据包（纯 Python）
   ├─ 试玩说明.md / DM技能测试.md / 木桶清单.md / 入岛手册校对稿.md
   ├─ registration.py / magic.py / effects.py / world.py / events.py / upgrade.py / guide.py / lobby.py
   ├─ quests.py / explore.py / graduation.py / warden.py   # 任务台、探索、个人故事、评审
   ├─ test.py / test_trial.py         # GameTest 数据包检查（需 dev/server.jar）
   ├─ fabric/                         # Fabric 模组源码（Java 21，Fabric Loader，1.21.11）
   ├─ dev/                            # 地图生成/打包/模组构建脚本，nbtdeps、rar-final 原图、0.10.1 地图等
   └─ dist/                           # 最新 0.10.1 发布包、数据包、模组 jar、独立试玩包
```

## 构建与测试

在 `witch-island/` 目录执行（Windows 下建议 `python -X utf8`）：

```powershell
# 数据包（纯 Python，无需其他依赖）
python -X utf8 build.py        # -> dist/WitchIsland-1.21.11.zip
python -X utf8 build_trial.py  # -> dist/WitchIsland-Trial-1.21.11.zip

# 数据包测试（需要先获取官方服务端；dev/get.py 会下载并校验）
python dev/get.py
python -X utf8 test.py
python -X utf8 test_trial.py

# 0.10.1 的地图、发布包（已有配套 0.10.1 正式 jar 时）
python -X utf8 dev/makehall.py
python -X utf8 dev/check_paths.py
python -X utf8 dev/pack.py 0.10.1
```

模组二进制构建（`fabric/buildmod.py`）需要本机 Minecraft 1.21.11 Fabric 实例，并将环境变量 `WIMC` 指向 `.minecraft` 根目录；`dev/` 下的改名/重映射缓存（`cnamed.jar`、`named.jar`、`libraries/`、`versions/` 等）**没有提交到本仓库**（体积大、属于本机环境），需要在目标机器上另行恢复。相关步骤见 handoff。

`witch-island/dev/rar-final` 是当前清理后的原地图副本（含 0.10.1 的全部箱桶与机关）；`dev/魔女岛 · 任务大厅 0.10.1` 是当前大厅地图。旧版本地图 `dev/rar-v4`、`dev/魔女岛 · 任务大厅 0.8.1` 与历史试玩世界保留作参考。旧 dist 包（0.9.1、0.10.0 等本机中间产物）没有同步，以本仓库的 0.10.1 包为准。

## 说明

- 构建/试玩相关的玩法截断与已知边界都在 `witch-island/新对话交接.md` 里，以该文件为准。
- License: MIT（`LICENSE`）。
