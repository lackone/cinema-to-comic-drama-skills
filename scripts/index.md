# 脚本工具索引

<!-- library-nav:start -->
文档ID：`tools` · 状态：现行 · [总索引](../index.md) · [上级目录](../index.md)
<!-- library-nav:end -->

在资料库可写工作副本中运行，环境准备见[环境与分发](../references/environment-and-distribution.md)。管理、校验与打包仅需Python标准库；媒体工具另按环境说明安装依赖。

| 常用操作 | 命令 |
| --- | --- |
| 找文档 | `python scripts/manage_library.py find 关键词` |
| 查技法卡，省略关键词列出全部 | `python scripts/manage_library.py find --techniques 关键词` |
| 查文档父级/引用/迁移，或技法卡来源/行号/使用处 | `python scripts/manage_library.py trace 文档ID或相对路径或技法ID` |
| 重建目录、返回导航、证据清单 | `python scripts/manage_library.py build` |
| 只检查目录结构 | `python scripts/manage_library.py check` |
| 完整校验 | `python scripts/validate_library.py` |
| 新片建档 | `python scripts/manage_library.py add-film --slug example-2026 --title 示例片 --year 2026 --prefix EX` |

新增电影的命令仅建立“待研究”报告、技能和证据目录；继续按[研究流程](../references/film-to-comic-drama-skill-workflow.md)处理真实素材。既有slug/技法前缀/文件不会覆盖。

开发源目录中的`tests/`负责合成媒体与结构回归，执行`python -m unittest discover -s tests -v`；测试与本地运行环境不进入分发包。

完整校验还会检查非待研究影片的卡片是否直接链接本片证据、报告与单片技能中的显式cue/列表、采样时间的有限性/顺序和重复格位。中文紧邻的技法ID可检索，补证任务`EV-DR-01`不会被当作`DR-01`引用；带完整前缀的ID范围会展开，`DR-01/02`等简写仍不展开。原字幕缺号允许保留。以上只验证引用与数据结构，不替代电影事实、字幕同步或声音核验。

<!-- library-children:start -->
## 下级目录与文档

| 稳定ID | 文档 / 入口 | 用途 | 状态 |
| --- | --- | --- | --- |
| `tool:manage_library` | [目录管理](manage_library.py) | 重建导航、全文检索、追踪迁移与待研究建档 | 现行 |
| `tool:validate_library` | [完整校验](validate_library.py) | 链接/锚点、可达性、JSON、技法、cue和元数据 | 现行 |
| `tool:build_contact_sheets` | [接触表工具](build_contact_sheets.py) | 全片或区间抽帧与持久定位索引 | 现行 |
| `tool:build_subtitle_anchors` | [字幕校验与锚点](build_subtitle_anchors.py) | 保留cue编号，检查格式/片长并生成定位 | 现行 |
| `tool:analyze_film` | [场景变化与稀疏OCR](analyze_film.py) | 算法候选和文字导航，不代替人工逐镜 | 现行 |
| `tool:check_environment` | [环境自检](check_environment.py) | 检查Python、FFmpeg、图片及可选OCR | 现行 |
| `tool:build_skill_package` | [技能包构建](build_skill_package.py) | 复制可分发文件，排除本地环境和影片本体 | 现行 |
| `config:project` | [依赖声明](../pyproject.toml) | 项目Python版本范围、依赖和既有下载源 | 现行 |
| `config:lock` | [依赖锁文件](../uv.lock) | 可复现的依赖解析结果 | 现行 |
<!-- library-children:end -->
