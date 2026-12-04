# 资料库结构、沉淀与扩展规范

<!-- library-nav:start -->
文档ID：`structure` · 状态：现行 · [总索引](../index.md) · [上级目录](index.md)
<!-- library-nav:end -->

## 最小目录与职责

```text
index.md                          总索引：三个日常入口
SKILL.md                          运行入口：任务路由与证据原则
library.json                      文档/电影登记、稳定ID、父级、迁移
films/
  index.md                        唯一影片目录：分析 / 技能 / 证据三联入口
  <film-slug>.md                   单片事实、分析与完整技法卡
  assets/<film-slug>/
    index.md                      本片证据清单（实际文件生成）
    source-metadata.json          实际片源属性
    frame-index.json / *.jpg      全片定位与抽帧（有才归档）
    subtitle-* / *.srt            字幕定位、校验与原字幕（有才归档）
    detailed-shots/               关键场次样本，材料较多时保留本片子索引
comic_drama_skills/
  <film-slug>/SKILL.md             本片可执行摘要
  film-reference-composition/     跨片组合规则
references/
  index.md                        按用途分组的资料目录
  techniques.md                   技法检索与选用
  film-to-comic-drama-skill-workflow.md  研究入库流程
  film-craft-analysis-matrix.md    工艺细读方法
  film-production-guidance-index.md  电影技法到生产阶段、特色与沉淀索引
  comic-drama-production-pipeline.md   漫剧制作与经验回流
  templates/                      分析、技法、单片技能、项目模板
  production-example.md           已有完整原创示范
  library-structure.md            本规范
  research-status.md              当前补证任务
  environment-and-distribution.md 环境与分发
  reviews/                        带日期的历史审查正文
scripts/index.md                  工具目录；其余文件为实际脚本
pyproject.toml / uv.lock           依赖与锁文件
tests/                            开发回归，不进入分发包
```

业务根目录保留影片、技能、资料、工具四区；本地环境和测试属于开发设施。总索引下面只有影片、资料、工具三个日常入口，技能由影片表直达。资料按组列出模板、示例和维护正文，不为单文件建立目录页。影片报告、slug和证据路径稳定，不随加片调整。

## 内容只维护一个权威位置

| 内容 | 维护位置 | 其他位置保留什么 |
| --- | --- | --- |
| 原片身份/版本、事件、完整技法依据与局限 | 单片报告，素材在对应证据区 | 技能与索引只做执行/检索摘要并回链 |
| 新片研究、工艺细读、通用生产 | 各自流程正文 | 入口只路由，单片只补特殊控制项 |
| 单片如何执行已沉淀技法 | 本片SKILL.md | 技法ID、成立条件、执行方法与验收摘要 |
| 按问题选用及组合机制 | techniques.md与组合技能 | 来源独立、冲突明确，不复制整份分析 |
| 单片/多片生产阶段覆盖、电影特色和规则状态 | film-production-guidance-index.md | 统一分类、阶段映射、扩展和回流规则；不重复维护单片事实 |
| 原创项目、试制及版本 | 用户项目中的制作包 | 有复用价值的经验再回流，项目剧本不混进电影事实 |
| 当前缺口、历史检查 | research-status.md、reviews各司其职 | 当前任务持续更新，历史数量不当现状 |
| 文档、父级、电影、迁移 | library.json | 导航/目录表自动生成，不手填多份相同清单 |

## 文档登记和查找

`documents`每项登记`id/path/title/kind/parent/status/summary`，单片文档加`film`。`films`登记slug、片名、年份识别字段、类型/调用方向、唯一技法前缀、研究状态和报告/技能/证据路径。路径用根目录相对路径和正斜杠。

稳定ID不因文件移动改变；合并掉的索引ID在`id_aliases`登记到现存ID。文件移动/合并在`migrations`记录旧路径、最终现路径及原因；所有历史去向直接指向当前正文，避免多层跳转。总索引ID为`library-index`；其余条目沿父级到总索引，父级为有效索引或单片证据目录，不能成环。

`current`表示现行规则，`partial`表示证据受限，`draft`表示待研究/未完成，`archive`表示历史。现行文档并不等于电影已全片核验；研究状态不因建立模板自动升级。页首ID/返回导航、目录表和证据清单是`<!-- library-... -->`生成块；正文和登记修改后重建即可。

```text
python scripts/manage_library.py find 道具
python scripts/manage_library.py find --techniques 接力
python scripts/manage_library.py trace production
python scripts/manage_library.py trace GO-07
python scripts/manage_library.py trace references/five-film-production-guide.md
python scripts/manage_library.py build
python scripts/validate_library.py
```

`trace`支持现ID、合并前ID、当前路径和迁移旧路径，返回父级、引用者/行号、引用目标、文件存在状态和当前SHA-256。它用于定位和依赖追踪；修改前仍应保存工作副本或版本记录，不能凭当前哈希恢复被删除的正文。缺正文时工具报错，不能用空文件冒充修复。

`find --techniques`直接读取各报告中实际定义的卡片，并检索总技法表中的标签，不再维护第二份卡片目录。结果带来源影片、研究状态、报告路径和卡片行号；`trace GO-07`进一步返回完整卡片、报告SHA-256、卡片内容的`definition_sha256`及文字引用位置（含明确ID范围）。卡片哈希不含所在报告的导航等其他内容，可用来判断制作期间是否改过这张卡；哈希是内容比对依据，不是电影观察已核验的证明。引用清单用于人工评估影响，不自动改写项目；库外项目需在项目中自行保留来源记录。

## 新增电影，不再新增一套目录体系

1. 查影片入口避免重复，确定作品、slug、版次、年份识别字段和未占用前缀。相同作品新版本优先沿用slug；并存多版本时再在证据目录加`versions/<version-key>/`，各版独立元数据、帧/字幕时码，报告注明默认版。未知版次不补造文件。
2. 运行建档命令（以下参数仅是示意）：

```text
python scripts/manage_library.py add-film --slug example-2026 --title 示例片 --year 2026 --prefix EX --genre 待研究
```

命令按登记中的模板位置建立待研究报告、技能和证据目录，自动进入影片表；拒绝重复slug/前缀和覆盖。它不生成电影事实或已验证技法。

3. 按[研究流程](film-to-comic-drama-skill-workflow.md)处理真实素材，先建立分析与完整技法卡，再写执行摘要和技法索引。只有字幕/静帧时保持`partial`，没有研究时保持`draft`。
4. 新增Markdown登记ID/父级；图片、JSON和SRT由证据清单按实际文件自动列出。新增电影只增加本片成果，持续扩充现有影片表与技法表，不再建“五片/十片版”平行说明书。
5. 重建、校验并做本片原创试调用；需要连续画面/原声才可确认的结论，先完成对应回看记录再升级证据。重要缺口到[当前补证](research-status.md)追踪。

技法前缀跨片唯一，旧卡ID不因排序重编。卡片须能回答“解决什么、何时成立、怎样执行、怎样验收、何时失效”；查找方便还不算完成沉淀。

## 组合与制作的闭环

制作先选当前场景要解决的问题，再取适用卡片；不同来源各有贡献，按场景目标和项目视觉规则处理冲突。使用[组合技能](../comic_drama_skills/film-reference-composition/SKILL.md)与[项目模板](templates/comic-drama-project-template.md)记录`来源/版本/技法 → 原创决定 → 场次/资产/画格 → 验收`。

电影证据是否支持该机制，与新项目能否有效实现它，是两条验证线。生成失败先判断是证据错误、条件不适用、剧本/分镜问题还是工具动作容量；分别修相应环节。实际试制反馈和可复用经验的回流统一按[制作流程](comic-drama-production-pipeline.md)末节，不能把项目新设计记成原片事实，也不能把未执行的方案写成成片通过。

## 修复与扩展原则

- 漏登记/目录过期：修library.json后`build`；断链/错锚点：按报错文件和行号定位，`trace`检查影响并改引用。
- 漏卡/摘要不一致：先修报告依据，再同步技能和技法表。非待研究影片的每张卡直接链接本片实际证据；文件存在仍不等于内容支持该结论。字幕/动作/声音错误须回看相应版本；自动校验不代替事实核验。卡片被撤回或合并时保留旧ID、更正理由和替代去向，同步停止在技能/总表中推荐误用，不删除旧ID后将编号分给别的机制。
- 先更新现有权威正文，独立且可复用才新建资料。先挂现有分组；只有实际独立材料很多、当前页难以查找时再加子索引，不预建空目录。
- 大范围移动前备份并核对源/目标，拒绝覆盖；确认内容已合并后再移除旧导航。真实漫剧项目放用户项目目录，保持方法库稳定。

每次增改运行`build`与完整校验；修改脚本再跑`python -m unittest discover -s tests -v`。校验文档登记、父级/可达、链接/锚点、生成块、证据文件、卡片、cue、JSON和技能元数据。分发只带当前四区、根入口和登记文件，排除环境/缓存/开发测试/影片本体，并再次校验，详见[环境与分发](environment-and-distribution.md)。
