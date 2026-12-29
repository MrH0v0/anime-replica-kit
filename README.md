# anime-replica-kit

将动漫道具、招式或法术复刻为可交互游戏效果的 Agent Skill 与 Codex 插件市场套件（适用于 Minecraft 模组及其他 2D/3D 游戏引擎）。

## 1.4.0 演出与实际作用

- [演出与空间](plugins/anime-replica/skills/anime-replica/references/direction.md) 从原片的蓄势和爆发反差出发，用玩家视角、遮挡和运动参照判断长兵器、环绕能量与巨型特效。
- [闪耀于终焉之枪](plugins/anime-replica/skills/anime-replica/cases/rhongomyniad.md) 对照掌中投影、插地、格蕾贯射和天降巨枪。随附两轮逐拍扣血和两版地形时差数据，可[离线重跑](plugins/anime-replica/skills/anime-replica/references/events.md#用记录复查)。
- [回归复查](plugins/anime-replica/skills/anime-replica/references/review.md#历史问题回归) 按原失败条件和相反情形重测。声音单独检查残乐、重复起音、取消与重入，增加风轮、回旋镖和冰桥三道迁移练习。

## 1.3.0 方块人动作

- [Minecraft 方块人动作与步法](plugins/anime-replica/skills/anime-replica/references/minecraft-motion.md) 从受力和支撑脚出发，说明如何在原版刚性四肢下表现重心转移，检查滑步、跳变和收势。附半砖踏步练习。
- [手持武器](plugins/anime-replica/skills/anime-replica/references/build.md#手持武器) 和[双视角复查](plugins/anime-replica/skills/anime-replica/references/review.md#手持武器复查) 把武器比例、握点和遮挡分开检查，用同一组输入对齐玩家视角与旁观视角的接触时刻。

## 包含内容

- **`.agents/plugins/marketplace.json`** 与 **`plugins/anime-replica/.codex-plugin/plugin.json`**：Codex 插件市场与插件清单。
- **`plugins/anime-replica/skills/anime-replica/`**：核心 Skill 本体
  - `SKILL.md`：按输入路由的精简入口与五条核心执行纪律。
  - `references/`：意图消歧（`intent.md`）、片源与生成图审查（`sources.md`）、逐帧与声音协议（`frames.md`）、分类型开发路线（`build.md`，覆盖物品/微动作、主动招式与材质交互、被动/时停/组合、召唤物与群体行为、声音重建）、自查复盘（`review.md`）、迁移练习（`trials.md`）。
  - `cases/` 收录《Fate》誓约胜利之剑、反转圣剑摩根、闪耀于终焉之枪三例，以及逐帧漏帧实录与排查表。
  - `assets/`：复刻卡模板（`workcard.md`）、3 张模组实机对照静帧与 4 段静音教学片段（`assets/clips/`，均为原创模组实机录屏，不含动画原片或原声）。
  - `scripts/frames.py` 与 `scripts/test_frames.py`：防漏帧、防旋转/镜像/隔行、带时间戳与 SHA-256 完整性校验的逐帧拼图工具及离线自测。
- **`evals/trial-key.md`**：独立存放的迁移练习评审核对页（与 Skill 正文隔离，避免被测代理提前读到答案）。

## 安装方式

详细中文说明见 [使用.md](使用.md)。

### Codex 插件安装（推荐）

```sh
codex plugin marketplace add MrH0v0/anime-replica-kit --ref main
codex plugin add anime-replica@anime-replica-kit
```

新对话中选择 **动漫道具与法术复刻**，或使用 `$anime-replica:anime-replica`。

卸载：

```sh
codex plugin remove anime-replica@anime-replica-kit
codex plugin marketplace remove anime-replica-kit
```

### 独立 Skill 安装（Codex 及其他 Agent Skills 工具）

将 `plugins/anime-replica/skills/anime-replica/` 复制到目标项目的 `.agents/skills/anime-replica/`（如不想把 5 MB 教学视频提交进 Git，可省略 `assets/clips/`）。

## 工具自测

事件检查仅用 Python 3.10+ 标准库。逐帧工具另需 Pillow 9.1+、ffmpeg 与 ffprobe。

```sh
python plugins/anime-replica/skills/anime-replica/scripts/test_events.py
python plugins/anime-replica/skills/anime-replica/scripts/test_frames.py
```

执行 `frames.py` 时请始终在工作区或临时目录输出，避免写入 Skill 或插件缓存目录。
