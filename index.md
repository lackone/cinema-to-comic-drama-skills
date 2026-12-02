# 电影研究与漫剧制作资料库｜总索引

<!-- library-nav:start -->
文档ID：`library-index` · 状态：现行
<!-- library-nav:end -->

日常只用下面三个入口。每部电影的分析、技能和证据放在同一行；通用资料按用途集中查找，单份示例和历史记录不再另设中转索引。机器登记见[library.json](library.json)，技能运行入口是[SKILL.md](SKILL.md)。

| 入口 | 用来做什么 | 常用直达 |
| --- | --- | --- |
| [影片与技能](films/index.md) | 查已分析电影，进入报告、可调用技能、证据；从这里持续加片 | [多片组合](comic_drama_skills/film-reference-composition/SKILL.md) |
| [技法与制作资料](references/index.md) | 选技法、读研究/制作流程、用模板和示例；按组查看维护与档案 | [生产指导索引](references/film-production-guidance-index.md) · [技法选用](references/techniques.md) · [制作流程](references/comic-drama-production-pipeline.md) |
| [工具](scripts/index.md) | 建档、全文检索、引用追踪、重建索引、校验与打包 | [结构规范](references/library-structure.md) · [当前补证](references/research-status.md) |

## 一条使用链

`新增电影 → 证据与分析 → 技法卡 → 单片技能 → 按问题跨片组合 → 剧本/资产/分镜/试制 → 验收反馈`

原片事实以报告与对应版本证据为准；技法执行摘要到单片技能查；共用制作步骤只维护一份。项目中的设计/生成/成片状态分别记录，试制反馈用于补充适用条件，不把新作品反写为电影事实。

每份文档保留稳定ID和上级入口。需要定位或修复时用以下工具；目录、迁移和扩展约定见[结构规范](references/library-structure.md)。

```text
python scripts/manage_library.py find 关键词
python scripts/manage_library.py find --techniques 接力
python scripts/manage_library.py trace production
python scripts/manage_library.py trace GO-07
python scripts/manage_library.py build
python scripts/validate_library.py
```

<!-- library-children:start -->
## 下级目录与文档

| 稳定ID | 文档 / 入口 | 用途 | 状态 |
| --- | --- | --- | --- |
| `entry` | [主技能入口](SKILL.md) | 任务路由、证据原则与受限使用 | 现行 |
| `catalog` | [机器可读目录](library.json) | 稳定ID、父级、状态、影片与迁移登记 | 现行 |
| `readme` | [项目说明](README.md) | 项目入口、电影技法使用边界、本地检查与分发说明 | 现行 |
| `films` | [影片案例索引](films/index.md) | 每片分析、技能、证据三联入口 | 现行 |
| `methods` | [技法、制作与维护资料](references/index.md) | 按用途集中查看技法、方法、模板、示例与维护 | 现行 |
| `tools` | [脚本工具目录](scripts/index.md) | 工具说明、常用命令与源码 | 现行 |
<!-- library-children:end -->
