---
name: cinema-to-comic-drama-skills
description: 分析电影或场景的叙事与视听工艺，沉淀有证据的单片技法，并指导原创漫剧的剧情、人物对白、资产、分镜、生成与后期。适用于电影研究、已有影片技法调用及多片组合；资料库维护时使用本库目录规范。
---

# Cinema to Comic Drama Skills

<!-- library-nav:start -->
文档ID：`entry` · 状态：现行 · [总索引](index.md) · [上级目录](index.md)
<!-- library-nav:end -->

从电影证据提炼可执行的原创漫剧方法。先查[资料库总索引](index.md)，按任务进入子索引，再读取必要正文；不要默认加载全部电影和历史记录。按用户语言回应，研究笔记默认中文。

## 任务入口

| 当前任务 | 先读什么 | 交付与边界 |
| --- | --- | --- |
| 查找已分析电影、版本或证据 | [影片索引](films/index.md) → 对应报告/证据目录 | 同片沿用slug；先核对版本，字幕与视频时码分别定位 |
| 分析新电影并入库 | [研究方法目录](references/index.md) → [新片流程](references/film-to-comic-drama-skill-workflow.md) | 依次完成建档、证据、场景、工艺、技法卡、单片技能、登记验收；未研究部分保持待研究 |
| 单片独立调用 | [影片索引](films/index.md) → 对应单片 `SKILL.md` → 报告/证据 | 以一部电影作为唯一参考源；按该片阶段映射选择剧情、资产、分镜、视频或后期规则，保留该片的证据限制 |
| 从创作问题选择技法 | [技法总索引](references/techniques.md) → [影片与技能](films/index.md) | 只选成立条件适用的机制；以报告核对证据，不凭片名推风格 |
| 多片组合调用 | [组合技能](comic_drama_skills/film-reference-composition/SKILL.md) → 各单片技能/报告 | 先为每部片分配独立职责，再处理规则冲突；保留各片来源、版次、证据和项目验收，不把多片平均成一个风格 |
| 查询生产规则和持续扩展方式 | [电影技法到漫剧生产指导索引](references/film-production-guidance-index.md) | 按维度码、生产阶段码和规则状态查询；新增影片沿用同一索引与沉淀闭环 |
| 制作原创漫剧或改一场戏 | [制作流程](references/comic-drama-production-pipeline.md) → [项目模板](references/templates/comic-drama-project-template.md) | 按静态漫画、有限动态或连续视频裁剪；来源→决定→资产/画格→验收 |
| 看填好的交接示例 | [制作示例](references/production-example.md) | 示例用于说明方法，不能当作用户已选故事或电影事实 |
| 新增文档、改结构、修复引用 | [结构规范](references/library-structure.md) | 更新library.json，重建索引并校验；保留稳定ID与迁移去向 |
| 安装、运行脚本、分发 | [工具目录](scripts/index.md) → [环境与分发](references/environment-and-distribution.md) | 先确认宿主可读取资源及本地执行权限；生成服务另由宿主提供 |

## 证据与原创原则

- 报告保存电影事实与完整技法依据，单片技能保存执行摘要，技法索引负责检索，共用流程保存生产要求；不在多处维护同一套完整操作步骤。
- 只描述实际读取、观看、采样或核听的内容。静帧不证明连续运镜/准确切点，SRT不证明原声表演/混音；观察、解释、推测与原创设计分开。
- 全片5秒接触表是导航，1秒密集样本仍不是逐镜日志。连续剧情、动作、表演和声音结论须有相应实际观看/核听记录；缺证时明确范围，不能冒称完整观片。
- 每项迁移连成：`片源/证据/原片时码 → 技法ID/成立条件 → 原创决定 → 场次/画格/资产/声音ID → 验收`。原片时码不能当项目镜长，文字方案不能当生成/成片验证。
- 只提取抽象工艺，不复用原片人物、演员形象、专属对白、独特美术或整场调度与剧情排列。系列与版本的角色经历、规则、菜单和时码分别核对。
- 只做分析或局部优化时交付相应部分。未知平台、画幅、风格、模型和规模标记待定，先完成独立部分；不擅自扩成整季。

## 环境与受限使用

阅读已有文本不要求Python。媒体工具使用Python 3.10–3.13（推荐3.12）与FFmpeg，抽帧/OCR依赖以pyproject.toml和uv.lock为准；不复制他人的.venv。首次运行与完整能力表见[环境说明](references/environment-and-distribution.md)。本库不内置图片、视频或配音生成服务。

片源本体留在用户素材位置；本库只存可分发的相对证据引用。新片入库需要可写副本，已读内容不因安装目录只读而伪称写入成功。若宿主只能接收本文件，仍按以上七类入库成果和证据原则整理实际提供的材料，直接交付能完成的文本，并说明配套案例、工具和资源不可用；不声称读取了缺失资料或完成未执行的检查。

## 目录维护与查错

结构与文档状态以library.json及其生成的总/子索引为准。正文ID不随标题或迁移改变，合并索引保留ID别名；现行规则、待补证状态和历史记录分开。查找不到文件时先沿总索引或使用管理工具检索/追踪，不能沿过期路径自行编造内容。

```text
python scripts/manage_library.py find 关键词
python scripts/manage_library.py find --techniques 创作问题或标签
python scripts/manage_library.py trace 文档ID或相对路径或技法ID
python scripts/manage_library.py build
python scripts/validate_library.py
```

新电影必须生成本片报告、证据目录和`comic_drama_skills/<film-slug>/SKILL.md`，并按[新片流程](references/film-to-comic-drama-skill-workflow.md)更新技法依据与登记；只建立待研究模板不算完成分析。
