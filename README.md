# Cinema to Comic Drama Skills

<!-- library-nav:start -->
文档ID：`readme` · 状态：现行 · [总索引](index.md) · [上级目录](index.md)
<!-- library-nav:end -->

基于电影案例研究和有据可查的视听工艺，帮助创作者将抽象技法迁移到原创漫剧的资料库。案例包括电影分析、证据索引、可调用的单片技能、共享技法、生产流程与脚本工具。

## 从这里开始

- [资料库总索引](index.md)：日常入口与工具。
- [影片案例与单片技能](films/index.md)：按电影查分析、技能、证据，并查看该片对小说改编、分集、资产、分镜提示词、视频、剪辑/声音和发布各阶段的适用指导。
- [原创漫剧生产流程](references/comic-drama-production-pipeline.md)：把指定电影的证据转成分阶段的原创制作决定。
- [电影技法到漫剧生产指导索引](references/film-production-guidance-index.md)：查单片/多片模式、电影特色维度、阶段覆盖、规则状态和持续沉淀。
- [技法总索引](references/techniques.md)：按创作问题查找并比较各片技法。
- [项目制作包模板](references/templates/comic-drama-project-template.md)：记录来源、项目决定、资产、分镜、生成、声音与验收。

## 使用原则

先明确当前要解决的创作问题，再选择有证据支持的影片技法。保留“来源证据 → 技法 → 原创决定 → 制作对象 → 验收”的对应关系；不同影片的规则分别注明条件，不把风格混成一个模糊平均值。

字幕和静帧可以支持各自范围内的文字、构图或状态观察，但不能单独证明连续运镜、精确切点、演员原声、灯具参数或混音。单片技能和报告标明各自覆盖范围；电影无法直接支持的制作阶段应标为原创选择或待验证。

## 本地检查

需要 Python 3.10–3.13。重建资料库导航并运行结构校验：

```powershell
python scripts/manage_library.py build
python scripts/validate_library.py
python scripts/manage_library.py check
```

运行开发回归测试：

```powershell
python -m unittest discover -s tests -v
```

工具依赖、媒体处理和技能包构建说明见[环境与分发](references/environment-and-distribution.md)。

## 目录

- `films/`：电影分析报告、证据目录与影片索引。
- `comic_drama_skills/`：单片技能和多片组合技能。
- `references/`：技法、研究/生产流程、模板、示例与维护记录。
- `scripts/`：资料库维护、媒体索引、校验和分发工具。
- `tests/`：开发回归测试。

公开分发前，请分别确认原创文档/脚本的许可，以及归档电影画面、字幕等第三方素材的再分发依据；本项目许可不自动覆盖第三方素材。
