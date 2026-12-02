# Agent Skills 分发与环境说明

<!-- library-nav:start -->
文档ID：`environment` · 状态：现行 · [总索引](../index.md) · [上级目录](index.md)
<!-- library-nav:end -->

## 能否让别人直接使用

本库按 Agent Skills 目录组织，根 `SKILL.md` 包含 `name`、`description` 和任务路由，配套文件通过相对路径读取。别人能使用哪些功能，取决于接收平台实际开放的文件、视觉和执行能力，上传技能不会自动提供这些能力。

| 接收方式与宿主能力 | 可使用范围 |
| --- | --- |
| 导入完整目录，能读取 Markdown 和图片 | 可调用已有影片案例、单片技法和跨片组合；无需运行 Python。 |
| 在上述基础上，能执行 Python/FFmpeg 并访问用户素材 | 安装依赖后可抽帧、建立字幕锚点、检测场景变化及进行 OCR。 |
| 只能上传一个 `SKILL.md` | 可按入口正文分析用户实际提供的素材；配套案例、流程文件、模板和脚本不会自动可用。 |
| 云端平台不能读取用户本机影片 | 用户须通过平台支持的方式提供影片、片段、字幕或静帧；本机路径不会把文件传到云端。 |

建议把完整主库作为一个技能目录导入。`comic_drama_skills/` 内的 `SKILL.md` 是主入口按需读取的子资源；直接单独上传其中一个文件会丢失它依赖的共享案例和相对链接。若目标平台要求每个技能独立成包，需另行重写资源路径并附带所需文件。

完整目录包括根`index.md`、`library.json`，以及影片、技能、资料、工具四个内容区；日常查找使用影片、资料、工具三个入口；迁移和新增按[结构规范](library-structure.md)执行。日常阅读从总索引进入，无需先加载历史审查。

本次在 Windows x64 / Python 3.12 下验证了环境、脚本和目录包；尚未在某个指定线上平台实测导入。平台是否支持 ZIP、目录上传、嵌套文件、包大小和本地执行，应以该平台当前能力为准。

## 环境与依赖

Python 范围为 **`>=3.10,<3.14`**，推荐 **3.12**。默认依赖声明在 `pyproject.toml`，具体版本锁定在 `uv.lock`；运行环境在每台机器上重新创建。

| 能力 | 依赖 |
| --- | --- |
| 阅读资料、编写原创方案和提示词 | 宿主的文本/视觉能力；不运行脚本时无需 Python。 |
| 校验资料库、生成技能包 | Python 标准库。 |
| 字幕时间校验、场景变化检测 | FFmpeg；抽帧输出选项要求 FFmpeg 5+，可使用系统版本或 `imageio-ffmpeg` 自带版本，无需单独安装 FFprobe。 |
| 接触表抽帧与排版 | FFmpeg、Pillow。 |
| 字幕 OCR | 上述环境加 NumPy、RapidOCR / ONNX Runtime；默认依赖已包含，使用 CPU，无需 GPU。 |

这些脚本不要求 API Key，不调用图像、视频或语音生成服务。首次安装需要联网下载 Python/依赖；依赖和 OCR 模型安装完成后，媒体处理可在本地离线运行。现用 RapidOCR 包内含 OCR 模型。

抽帧和字幕工具不会自动完成连续看片或听音轨。要确认真实运镜、剪切、动作过程、对白表演或声音层次，宿主还须具备相应视频/音频读取能力；没有这些能力时仅分析可见样本和文字，明确待核验内容。

脚本使用跨平台 Python/FFmpeg 接口，但当前实际验证环境为 Windows x64。其他系统和架构应先确认依赖有可安装版本，再运行环境自检；不要直接复制其他系统的 `.venv`。

## 首次安装与自检

先安装 `uv`，进入完整资料库的工作副本根目录。`uv` 未安装而已有 Python 时，可运行 `python -m pip install uv` 安装它。随后执行：

```text
uv sync --locked --python 3.12
uv run --locked python scripts/check_environment.py --ocr
uv run --locked python scripts/validate_library.py
```

环境自检会检查 Python 范围、Pillow、FFmpeg，并用一张空白合成图执行一次 CPU OCR 推理；失败时返回非零退出码。只检查抽帧环境时可省略 `--ocr`。

本库是脚本与资料目录，未配置为可编辑安装的 Python 软件包；依赖由上述 `uv sync` 命令管理。默认下载源配置在 `pyproject.toml` 中；首次安装需要能访问该源。无需激活虚拟环境，使用 `uv run --locked python ...` 即可运行脚本。

仅阅读已有技法无需安装环境。需要新片入库时，资料库必须可写；宿主安装目录只读或共享时，先把资料库复制到用户项目中，再在副本中创建案例和更新索引。当前工作目录应为该副本的根目录。

## 媒体处理示例

以下命令中的 `input.mp4` 与 `input.srt` 由使用者提供，输出写入当前工作副本。

```text
uv run --locked python scripts/build_contact_sheets.py input.mp4 films/assets/example-film-2026
uv run --locked python scripts/build_subtitle_anchors.py input.mp4 input.srt films/assets/example-film-2026
uv run --locked python scripts/analyze_film.py input.mp4 films/assets/example-film-2026
```

关键片段可用 `--start-seconds`、`--end-seconds`、`--interval 1` 和独立 `--prefix` 抽帧。`frame-index.json` 或带前缀的索引以 `sheet`、`tile_number`、`row`、`column` 定位实际保留的接触表，后三者从 1 开始计数；`timestamp_seconds` 是采样网格的影片时间，用于导航，不是逐镜剪切记录。

已有示例的接触表保留原来的采样标记，不因工具更新重新宣称逐帧精确。关键对白、运镜或剪辑结论仍须在对应版本视频中连续核对。

`build_subtitle_anchors.py` 校验字幕格式、顺序、重叠和是否超出视频时长，**不自动确认音画同步**。JSON 版本 2 的 `cue_number` 保留原 SRT 编号（无编号则为 `null`），`sequence_number` 是保留的非空字幕顺序。`first_cue_seconds` 只表示最早字幕的开始时间；旧字段 `first_cue_video_offset_seconds` 已移除，`synchronization` 默认是 `unverified` / 空偏移。需按[连续回看记录](templates/film-analysis-template.md#连续回看补证记录)核对多个实际对白点，才能登记同步结论；字幕覆盖不到的区间不等于没有对白。

编码自动识别不能可靠区分所有 GB18030/Big5 文本；文字乱码时，根据实际来源显式指定，例如：

```text
uv run --locked python scripts/build_subtitle_anchors.py input.mp4 input.srt films/assets/example-film-2026 --encoding big5
```

输出的警告用于人工复核，不会自动平移时码或修改原 SRT。已有两片字幕报告使用归档 `source-metadata.json` 的片长重建，时长来源单独标记；这不代表重新探测了影片或完成了音轨匹配。

OCR 不可用时，已建好的环境可跳过同步和 OCR：

```text
uv run --no-sync python scripts/analyze_film.py input.mp4 films/assets/example-film-2026 --skip-ocr
```

如果只有系统 Python 和 FFmpeg，也可直接使用 `python scripts/analyze_film.py input.mp4 evidence --skip-ocr`；此路径不需要 NumPy、Pillow 或 RapidOCR。没有脚本执行或媒体读取能力时，按入口的证据受限方式处理用户上传的素材。

## 生成分发包

在资料库根目录运行：

```text
python scripts/build_skill_package.py --output ../skill-dist --zip
```

也可用 `uv run --locked python` 执行同一命令。生成的目录和 ZIP 分别为 `../skill-dist/cinema-to-comic-drama-skills/` 与 `../skill-dist/cinema-to-comic-drama-skills.zip`；ZIP 只有一个同名顶层目录，根下即为 `SKILL.md`。

脚本会先校验源资料库，再复制约定的技能文件与资源，排除 `.venv`、Git 目录、缓存、开发测试、本地 `.env` 文件和原始视频，并再次校验生成包。输出必须与源资料库互不包含。已有输出默认不会覆盖；明确需要替换时再加 `--force`。

完整包保留影片案例、接触表和已归档的字幕，方便离线核对。公开发布前应确认这些第三方素材的使用与再分发依据，并明确原创文档和脚本的复用条款，例如加入由发布者选定的 `LICENSE`。原创部分的许可不自动覆盖影片画面或字幕。

## 接收端验收

导入后在新会话中检查以下实际请求：

1. “用《极度深寒》的空间技法设计一个原创六格场景。”应能读取本片技能及案例，并说明采用的技法。
2. “组合两部已入库影片的手法。”应分别注明各片的戏剧功能，不平均混合风格。
3. “只有这三张截图，分析并沉淀技法。”应限定证据覆盖，不声称看过全片或核听音轨。
4. “把选定技法用于一场原创对话戏，给出剧本、道具、分镜与配音计划。”应能读取工艺分析矩阵、生产流程与项目模板，建立来源到场次/资产的对应，并区分设计与实际生成；不自动扩写成完整系列。

有本地执行能力时，再运行环境自检和自己的短片处理。新影片入库须按[研究流程](film-to-comic-drama-skill-workflow.md)第1–7步生成案例、证据、单片技能及登记，再重建索引和校验；没有资料库写权限时，交付文本成果并说明尚未写入文件。
