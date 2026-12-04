# 2013｜《星际传奇3》（部分核验）

<!-- library-nav:start -->
文档ID：`film:riddick-2013` · 状态：部分核验 · [总索引](../index.md) · [上级目录](index.md) · [分析](riddick-2013.md) / [技能](../comic_drama_skills/riddick-2013/SKILL.md) / [证据](assets/riddick-2013/index.md)
<!-- library-nav:end -->

## 研究范围与版本

《Riddick》（2013；中文常用片名《星际传奇3》）是David Twohy编剧/执导的作品。AFI资料列出公映长度119分钟、摄影David Eggby、剪辑Tracy Adams，主要演员包括Vin Diesel（Riddick）、Jordi Mollà（Santana）、Matt Nable（Boss Johns）、Katee Sackhoff（Dahl）、Dave Bautista（Diaz）。[AFI Catalog](https://catalog.afi.com/Catalog/moviedetails/69654) Universal Pictures家庭发行页记片长1小时59分钟，并列有Unrated Director’s Cut版本。[Universal Pictures](https://www.universalpicturesathome.com/movies/riddick)

本地文件为`星际传奇3.1080p.BD中英双字[66影视www.66Ys.Co].mp4`，实测片长02:06:47.620、1920×1080、23.98fps、16:9；仅有一条`und`标记的AAC立体声轨，语言未能由元数据确认。SRT文件名标为720p，而视频为1080p；分辨率不同本身不表示字幕错位。实际静帧对读已确认时间关系随段落改变，详见下表。AFI/Universal的119分钟和本地126:47也不一致，**不能只靠片名或文件名确认Unrated版/完全对应版本**。以下时码一律是本地MP4时码。

原SRT编码GB18030，共918条，首条是00:00:13.049的网站水印文本；片名条cue 8在00:01:44.770；其后剧情对白约到00:10:56才开始。cue 918结束于01:55:05.025，之后本地视频仍有约11分43秒。这11分43秒是“外置SRT时码未覆盖的文件区间”，不是片尾长度；本轮确认其中仍有动作、离场对白及政权线尾声。字幕格式总体可解析，cue 801的开始点为01:34:37.451，前一cue 800结束于01:34:37.994，二者重叠**0.543秒**。保留原cue编号、原SRT与时间，不猜改重叠，也不推断字幕/影片同步。[cue验证](assets/riddick-2013/subtitle-validation.json) · [锚点](assets/riddick-2013/subtitle-dialogue-anchors.md) · [SRT原件](assets/riddick-2013/%5Bzmk.pw%5DRiddick.2013.BluRay.720p.x264.DTS-HDWinG.srt)

### 覆盖范围与本轮更正

既有30秒导航为254个样本/8页，5秒导航1,522个样本/61页。原15个局部窗口有810个样本；本轮另补12个窗口、762个样本，间隔1、2或3秒。窗口间有重叠，样本合计不是独立镜头数。本轮重开30秒导航第1–7页并阅读指定补核页，实际页码见[细读索引](assets/riddick-2013/detailed-shots/index.md)。未连续观看全片、未核听唯一音轨，不建立逐镜、原声或同步完成的结论。

**先撤回错误对应，再使用分析**：旧稿把SRT时码当作本地视频时码，导致00:28的水边捕食者被写成犬形同伴、01:30的受制谈话被写成60秒协议、01:40附近的冲突被写成父子证词对话。原文件保留；这些旧窗口的场义须按新表重标，不能继续用文件名证明场景。

| 维度 | 当前可用的内容 | 实际依据/限制 |
| --- | --- | --- |
| 版本与时间层 | 前段有较长政权回顾；离场后另有政权线尾声 | 本地静帧可见内容；具体发行版名称尚未确认 |
| 剧情与人物 | 按本地画面重新分段，外置字幕另列文本来源 | 导航和局部静帧，不是连续场次日志 |
| 生物/空间/道具 | 区分犬形同伴、水中长尾捕食者、燃料件、信号面板、载具 | 可见形态与人物位置可查；连续行为/设备机理未核 |
| 摄影与色光 | 可比较荒地暖色、政权厅堂冷色、雨夜局部光的静态作用 | 不反推焦段、灯具、连续运镜、真实切点或动作速度 |
| 对白与声音 | 外置SRT、画内中文、画内英文分别对读 | 画内英文也是字幕证据；没有核听原声，不认证混音/语气 |

### 外置字幕与本地画面分别定位

下表的差值是“一个被抽到的画内文字时点减外置cue开始点”，**不是测得的同步偏移**：字幕可持续显示，名义样本也有解码误差。早段、中段和后段相差达数分钟，足以否定直接用SRT时码定位本地场景，却不足以拟合整片平移或断定哪一版本剪了什么。原SRT和旧验证JSON均不改。

| 外置SRT文字/时码 | 本地视频可见的对应文字 | 差值示例 | 证据 |
| --- | --- | --- | --- |
| cue 22，00:12:30.816，“你现在是大元帅了” | 00:12:30画内“You are the Lord Marshal now” | 约−0.8秒 | [直接对照帧](assets/riddick-2013/review-match-early.jpg) |
| cue 62，00:15:21.532，介绍Krone | 00:20:30画内“This guy with the fucked-up face, Krone” | 约+308.5秒 | [直接对照帧](assets/riddick-2013/review-match-flashback.jpg) |
| cue 103，00:31:41.115，“要下雨了” | 00:37:33画内“Rain” | 约+351.9秒 | [天气页第17格](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-02.jpg) |
| cue 759，01:30:28.997，60秒松绑条件 | 01:36:21画内“In 60 seconds you’re gonna take these chains off of me” | 约+352.0秒 | [协议页第19格](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-01.jpg) |
| cue 902，01:54:27.704，“你是个虎父” | 02:00:19画内“you keep a strong spine” | 约+351.3秒，且译义不同 | [末句第25格](assets/riddick-2013/detailed-shots/review-last-line-contact-sheet-01.jpg) |

机器可读记录见[静帧对照JSON](assets/riddick-2013/review-subtitle-comparison.json)。cue 801的0.543秒重叠只存在于外置字幕时间轴；不能把本地01:34:37当对应的声画边界。未经后续连续对齐，不制作全片“修正版”字幕。

## 一句话拆解

影片把失去权位与身体优势的Riddick放回最低生存状态，让他重新学习环境，再主动暴露身份引来带着交通工具的猎人；天气迫近使猎人和猎物都成为潜在猎物。合作、燃料、载具和父子往事的判断各自结算，离开当前星球仍没有完成归乡目标。

## 全片故事与节奏地图

以下时间属于本地MP4，边界为导航区间。外置cue只作另一个版本的文本索引；不会再将其时间直接写入视频列。

| 本地视频导航区间 | 可定位事件/转折 | 具体叙事工作 | 证据与仍需补核 |
| --- | --- | --- | --- |
| 00:00–00:12:20 | 负伤、被弃的Riddick面对荒地捕食者、水域和伤口 | 人物声望退到身体能否支撑下一步的问题；伤势、可达水面和遮蔽比传奇称号更先决定行动 | overview第1页；无对白动作的接触、疗伤因果与时间压缩待连续回看 |
| 00:12:25–00:21左右 | 政权回顾展开：主位、刺杀压力、Vaako、归乡要求及Krone带路/背叛线 | 解释“为何失去既有位置”，把目标从保持权位改为寻找家乡；当前荒地线与过去政权线分开 | overview第1–2页、[00:20:20–00:20:39](assets/riddick-2013/detailed-shots/review-flashback-match-contact-sheet-01.jpg)；不能把这段全算当前求生 |
| 00:21–00:30:20 | 观察地形/生物、准备工具，面对水中长尾捕食者 | 能力通过准备、试探和反馈重新建立；00:28的生物不是犬形同伴 | [环境试探第1页](assets/riddick-2013/detailed-shots/review-environment-test-contact-sheet-01.jpg)、[第2页](assets/riddick-2013/detailed-shots/review-environment-test-contact-sheet-02.jpg)；毒素/耐受的完整因果不能由静帧补造 |
| 00:30:20–00:35:30 | 与犬形生物同行/互动，探索人造设施及可用物资 | 从单人求生增加关系、补给与离开机会；物种和个体状态分开记 | [犬形个体出现的出口样本](assets/riddick-2013/detailed-shots/review-water-exit-contact-sheet-02.jpg)、overview第2页；第一次接近和成长时间省略仍待回放 |
| 00:35:30–00:38:30 | 食物/同伴互动、异常生物线索与远处雨幕；随后主动开启信标并被识别 | 看似救命的通讯同时公开逃犯身份和死亡赏金，离开机会带来猎杀成本 | [天气第2页](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-02.jpg)、[扫描第3页](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-03.jpg)；界面可见识别/激活提示，不等于核实真实通讯技术 |
| 00:38:40–00:51:40 | 第一批赏金队抵达，第二组带不同装备/目的的人随后到来 | 同一目标并不意味着相同目的；Santana的猎取与Boss Johns的追问不能并成统一团队意志 | overview第3页；两队完整名单、到达因果和每人权限待连续确认 |
| 00:51:40–01:09 | 物资清点、陷阱缺口、诱饵/假人质和搜寻发生，人物不断误判对手位置 | 库存异常预告场地已被他人使用；拥有更多武器不等于拥有更多信息 | [库存窗口](assets/riddick-2013/detailed-shots/review-inventory-contact-sheet-02.jpg)、overview第3–4页；旧稿将外置cue 391–407提前到本地00:57，现不沿用 |
| 01:09–01:19:40 | “FAIR/TRADE”提示、燃料件失窃、两船兼容争论与再次求援提议 | 通讯、飞船启动和谁掌握关键件是不同瓶颈 | [兼容讨论](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-03.jpg)、[求援提议](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-04.jpg)；01:12旧面板操作不再当作此处求援成功证据 |
| 01:20–01:35:40 | 期限/交割讨论，Riddick进入受制位置；Johns追问儿子的历史 | 资源控制与事实判断同时交锋，但不是同一项谈判 | overview第5–6页；拷问、同伴遇袭与拘束变化的逐项动作须连续复核 |
| 01:36:15–01:38:55 | 60秒条件、雨中生物数量的疑问、两艘船的分配；Santana坚持不解链 | 信息优势使被绑者有议价能力；接受交易与实际松绑之间仍有阻力 | [协议第1页](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-01.jpg)、[第2页](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-02.jpg)、[第3页](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-03.jpg) |
| 01:39–01:45:30 | 雨夜威胁逼近，人际对峙、武器位置与外部危险重叠 | 追捕目标从唯一威胁变成临时协作资源；新的威胁不会自动消除旧争执 | overview第6页；真实开枪/击中、死亡与谁先出发待连续回看 |
| 01:46:10–01:48:20 | Riddick与Boss Johns讨论小Johns的死亡、药物与是否愿牺牲孩子 | 收到一项证词不意味着接受；父亲的记忆和行动选择可以不同步 | [证词第2页](assets/riddick-2013/detailed-shots/review-johns-testimony-contact-sheet-02.jpg)、[第3页](assets/riddick-2013/detailed-shots/review-johns-testimony-contact-sheet-03.jpg)；原声/独立旁证未核 |
| 01:48:40–01:50:30 | 找到燃料件仍面临一辆可用载具、部件被拔和返程分配 | 物资数量、载具状态和可载人数分账，拿到关键件并没有结束任务 | [载具第2页](assets/riddick-2013/detailed-shots/review-vehicle-choice-contact-sheet-02.jpg)；拆件者与实际过程不能只由一方指控确认 |
| 01:50:30–01:59:30 | 雨中抵挡、人员/物件转移、飞船接近与接回Riddick的画面 | 对他人的判断要由是否实际回救来检验，仍需区分每人的离场状态 | overview第7页、[结尾第1页](assets/riddick-2013/detailed-shots/review-ending-contact-sheet-01.jpg)、[第2页](assets/riddick-2013/detailed-shots/review-ending-contact-sheet-02.jpg)；完整救援路线/人数待连续确认 |
| 01:59:30–02:00:25 | 分船离开后的对话，未来去向与“strong spine”结算 | 当前脱困、Johns的立场与回家目标分别收束；不是“你是个好父亲”的直译 | [末句窗口](assets/riddick-2013/detailed-shots/review-last-line-contact-sheet-01.jpg) |
| 02:00:45–02:02:50 | 回到冷色权力空间，伤痕男子和女性提供Vaako线索，Riddick追问其生死 | 追加一条未完目标；主角离开荒星仍要面对此前政治线 | [尾声第4页](assets/riddick-2013/detailed-shots/review-ending-contact-sheet-04.jpg)、[第5页](assets/riddick-2013/detailed-shots/review-ending-contact-sheet-05.jpg)；该段时间层/完整对白待回放，不替未辨角色补姓名 |
| 02:03附近–02:06:47 | 已见演职员表样本 | 演职员表区间与SRT覆盖区间是不同概念 | overview第7–8页；精确切入点与尾部声音未核 |

## 人物目标、信息与能力分别建账

| 人物/关系 | 目标与所持资源 | 变化和代价 | 本轮更正/限制 |
| --- | --- | --- | --- |
| Riddick | 荒地线先求生，随后获得离开能力；过去政权线的归乡目标尚未完成 | 主动公开身份换来携带船只的猎人；受制后仍以环境知识/燃料件位置取得条件 | 自述是自述；工具使用与生理耐受的完整过程未核，不把某个姿势当万能能力 |
| 犬形同伴 | 与人类共享局部空间、食物与观察机会 | 关系通过距离、食物回合及互相反应可见；00:37附近它对异常线索有反应 | 00:10和00:28的其他生物不能自动当同一只伙伴；不同物种的资产身份分开 |
| Santana与Boss Johns两队 | 共享追捕对象，赏金、活捉/杀死倾向、装备与个人追问并不相同 | 船只、燃料、武器和信标掌握者不同；雨势迫使部分人改变目标 | 不用“佣兵都同意”跳过分歧；各队成员去向仍要逐人核对 |
| Dahl | 拥有技术知识、武器与任务回应，能质疑兼容性和局势 | 01:18:40–01:18:56的画内文字明确反驳“能源一样即可用”的提议 | 不把她缩成性化对白的对象；性化挑衅不是已发生行为、关系承诺或松绑合约本身 |
| Boss Johns | 追索儿子死亡说法，同时要带队离开 | 01:46–01:48拒信指控；末段行动与“strong spine”回应构成另一条评价线 | 不是听到新说法就接受；“spine”的意象不能直接改写成好父亲认证 |

## 摄影、空间、光色与表演的可用观察

| 可见结构 | 静帧依据 | 对原创漫剧的用途 | 观察边界 |
| --- | --- | --- | --- |
| 暖色荒地与冷色权力空间分层 | overview第1–2页及结尾第4页 | 用视觉状态帮助区分过去政权/现在荒地/尾声，配合人物目标与转场信息 | 色彩不是唯一时间标记；不能由暖冷直接推断时间顺序 |
| 洞口、浅水与长尾生物的距离 | 环境试探第1–2页 | 先交代人物、可退位置和威胁接近范围，再设计接触/反馈画格 | 静帧不能证明运动速度、毒素机理或真实接触点 |
| 被锁者与持械群体的反向权力 | 60秒第1–3页 | 身体处于低位/受制，不等于信息处于低位；构图同时让束缚和听众反应可读 | 不是原片运镜/剪辑模板；语气与停顿未经核听 |
| 雨夜局部光与反光地面 | overview第6–7页、载具/结尾窗口 | 用光源、洞口和固定地标维持方向；光强变化需与人物/道具状态一起连续登记 | 不把PB的“光可伤害生物”规则移入本片；相同夜景不表示相同生态 |
| 脸部反应与支持/拒绝的身体姿态 | 证词第2–3页、末句窗口 | 对话分镜保留听者反应和下一项行动，避免只排说话头像 | 一张脸不能证明内心、演员节拍或台词原声效果 |

## 深度场次拆解与制作推演

### 1. 环境试探与同伴关系先分清对象

[00:28:20–00:29:58](assets/riddick-2013/detailed-shots/review-environment-test-contact-sheet-01.jpg)见浅水、长尾捕食者、工具及人物在水边的位置；[第2页](assets/riddick-2013/detailed-shots/review-environment-test-contact-sheet-02.jpg)有试探距离和人物应对。水域出口窗口仍有捕食者；犬形个体在[00:31:24之后](assets/riddick-2013/detailed-shots/review-water-exit-contact-sheet-02.jpg)才与该水域场面同框。另看[00:35:51–00:36:42](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-01.jpg)及[00:36:45–00:37:57](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-02.jpg)，才能讨论后来的食物/同行互动。旧稿将水边捕食者的样本作为伙伴关系依据，现撤回。

方法是“对象身份→状态→尝试→反馈”，先避免把不同生物合成一个角色。原创试探只在已经设定的世界规则内展开，测试可以失败；不能因为主角很强就省略准备和反馈。伙伴关系另外记录双方如何接近、回避、交换或改变路线，不能由同框就宣告驯化完成。RDK-01与RDK-02分别负责这两项工作。

### 2. 主动发信号：解救自己的手段也招来猎杀

[00:38:06–00:38:27](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-03.jpg)可见按钮操作、扫描线、人物身份和“赏金双倍/死亡回收”的界面文字。这里的具体张力是：他需要别人带着船来，暴露的却是能让别人想杀他的身份。外置cue 108–113可查译文，视频应按本地00:38附近找。

后段[01:19:10–01:19:28](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-04.jpg)有人提议恢复信标并谈支援等待，角色从追捕者转成需要求援的人。初次主动招来猎人、后来猎人求援是不同使用者和目的，不能只用后一次对白替代整条信号链。原创通讯表列发送者、接收者、暴露内容、等待和能带来的实际能力；不要把按钮按下直接写成援军已到。

### 3. 燃料件兼容：争执让技术知识改变权力

[01:18:32–01:18:58](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-03.jpg)直接可读合并能源件的提议、Dahl对额定量/芯片/兼容的反驳和Johns确认“两艘船不兼容”。外置cue 549–566只定位文字，原稿的本地01:12–01:14窗口不再作为这场技术争论的证明。

这场并不靠讲一套科学百科，而是用“一个人提出捷径—掌握知识的人指出限制—指挥者更改方案”推进权力变化。原创道具卡先列接口、持有人和可用状态，再让角色的专业知识改变一次决定。电影单位和设备说明是虚构设定/译文，不据此写现实工程规格。

### 4. 60秒条件：人物受制，信息却有优势

本地[01:36:15–01:38:13](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-01.jpg)、[第2页](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-02.jpg)、[第3页](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-03.jpg)才对应外置cue 758–783。Riddick仍有锁链，提出松绑、取燃料件和离开；别人追问雨和生物数量，Johns谈两艘船归属，Santana仍要求锁链不解。

这使身体控制权、环境知识和离开资源彼此制约。“一分钟内你们会松绑”是人物施压/预告，不能据SRT计算实际剪辑是否正好60秒。性化挑衅是对白中的另一个行为，不能把它误当已经发生的亲密关系或资源交易必需条款。原创可让被困工程师知道排水何时失效、而武装者掌门禁；每项条件要落到可验证动作，而不是只加倒计时数字。

### 5. 父子证词与spine意象：判断由下一步行动检验

[01:46:20–01:47:58](assets/riddick-2013/detailed-shots/review-johns-testimony-contact-sheet-02.jpg)、[第3页](assets/riddick-2013/detailed-shots/review-johns-testimony-contact-sheet-03.jpg)对应外置cue 830–858的争论。Riddick的指控、Johns的拒信和关于牺牲孩子的追问分别有发言者；药物/人格评价是角色话语，不升级为客观诊断。

画内英文在01:46:52–01:46:54以“a spine”批评儿子缺少骨气；[02:00:19附近](assets/riddick-2013/detailed-shots/review-last-line-contact-sheet-01.jpg)又对Boss Johns说“you keep a strong spine”。外置cue 842译成“没种”、902译作“你是个虎父”，掩盖了同一意象对两代人的比较。可分析为对当下担当/骨气的回应，不能直接写“你是个好父亲，因此完全和解”。原创对话让证词判断、情绪接受和是否回救分开变化；复现意象要有新的行为依据，不必强制对方接受过去的全部说法。

### 6. 拿到关键件，仍未拥有离开能力

[01:49附近](assets/riddick-2013/detailed-shots/review-vehicle-choice-contact-sheet-02.jpg)的画内文字对应外置cue 865–876：两个能源件、一辆可用载具、缺失部件和徒步方案。此处的关键不是再发一次“大招”，而是已经解决的资源问题暴露了运载/返程问题。谁拆件、何时拆、是否故意，须与角色指控分开核实。

原创资源台账分别列数量、规格、所在地点、载具状态、可载人数与返程距离。若方案写“找到电池所以全员逃走”，逐人核对下一步靠什么移动；不用临时添加无限座位来取消已建立的冲突。

### 7. 天气预告：追捕冲突在共同威胁前改写

[00:37:33–00:37:57](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-02.jpg)先有雨的谈话、同伴反应、远处成片雨幕；[01:18:22–01:18:30](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-03.jpg)又把它带进人物的当下判断，01:37附近的争论明确问雨要下多久、泥中还藏着多少威胁。暖色远景中的云/雨不是单纯美术气氛，而是会改变计划的环境线索。

解释是威胁层次改变了：抓住一个人不再足以解决安全，能否离开、谁掌握环境信息变得更重要。尚未逐场验证生物繁殖、雨量阈值等生态机制，不补成科学规则。原创预警表记可见信号、谁相信、谁不信、哪项旧计划会失效；若天气变化后任务和关系完全不变，就只称氛围。记为RDK-07。

### 8. 脱困与归乡分账，尾声另起权力问题

[01:59:55–02:00:19](assets/riddick-2013/detailed-shots/review-last-line-contact-sheet-01.jpg)收束离场关系和回家话题；[02:01:15–02:02:27](assets/riddick-2013/detailed-shots/review-ending-contact-sheet-04.jpg)在另一套冷色权力空间里追问Vaako。不能把这段算成演职员表，也不能用没有覆盖它的外置SRT补出全部对白。

原创连载将“当前危险是否解决”“关系改变到哪一步”“远目标是否完成”列三栏。先交付本段的可见结果，再用与已有目标有关的新信息延长故事；下一段是否存在由项目需要决定，不能把故意缺结局当续看钩子。记为RDK-08。

## 技法卡

八项均为`evidence-limited`：可用于相应结构、空间和状态设计，尚未成为动作/声音模板或项目试制结论。下列视频区间与SRT各自定位。

| 技法ID/维度 | 执行规则 | 本片证据 | 可落地与验收 | 失效条件 |
| --- | --- | --- | --- | --- |
| `RDK-01` 环境条件试探 | 先辨认对象与现象，再做有限尝试、读取反馈并更新行动 | 本地00:28:20–00:29:58；[水边捕食者第1页](assets/riddick-2013/detailed-shots/review-environment-test-contact-sheet-01.jpg)、[第2页](assets/riddick-2013/detailed-shots/review-environment-test-contact-sheet-02.jpg)；外置cue 80–85另定位 | 对象/假设/尝试/反馈/下一步表；验收：反馈会改变一个选项 | 不把捕食者错当犬形同伴；静帧不证明完整毒素/耐受机制 |
| `RDK-02` 同伴关系的相互反馈 | 用双方接近、回避、食物回合与路线反应积累关系，保留对方独立状态 | 本地00:35:51–00:37:57；[食物回合](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-01.jpg)、[同伴/天气页](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-02.jpg) | 物种/个体/关系状态账；验收：双方反应影响下一步，不是免费工具 | 不以同框证明驯化，不把00:10/00:28不同生物合并为伙伴 |
| `RDK-03` 信号与暴露成本 | 分清初次主动暴露与后来求援；记发送者、身份信息、接收者、回应时间及不能替代的能力 | 本地00:38:06–00:38:27及01:19:10–01:19:28；[身份扫描](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-03.jpg)、[再求援](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-04.jpg)；外置cue 108–113、571–577 | 信号/回应/风险/实得能力表；验收：求援与启动飞船分别结算 | 画内激活提示不验证无线技术；旧01:12面板不是后段求援成功证据 |
| `RDK-04` 限时协作协议 | 区分预测式施压、条件、双方让步和实际履行；控制权仍可分散 | 本地01:36:15–01:38:13；[条件](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-01.jpg)、[协商与阻力](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-03.jpg)；外置cue 758–783 | 条件/验证/时钟/动作状态板；验收：成交后仍核对锁链、资源和行动 | 不由台词测得60秒镜长；性化夸口不当亲密关系或合约已执行 |
| `RDK-05` 接口兼容与资源冲突 | 分列数量、规格、持有人、位置、设备状态、载具人数与替代路线 | 本地01:18:32–01:18:58、01:49附近；[兼容争执](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-03.jpg)、[载具窗口](assets/riddick-2013/detailed-shots/review-vehicle-choice-contact-sheet-02.jpg)；外置cue 549–566、865–876 | 资源/设备/人员对照表；验收：资源获得只改变相符能力 | 不把角色指控当已见拆件过程，科幻单位不是工程规格 |
| `RDK-06` 证词与行动判断 | 分列事实主张、依据/利益、拒信与后续行动；注意同一意象的前后变义 | 本地01:46:20–01:47:58、02:00:19附近；[证词](assets/riddick-2013/detailed-shots/review-johns-testimony-contact-sheet-02.jpg)、[反应](assets/riddick-2013/detailed-shots/review-johns-testimony-contact-sheet-03.jpg)、[末句](assets/riddick-2013/detailed-shots/review-last-line-contact-sheet-01.jpg)；外置cue 830–858、902 | 证言/关系/行动账；验收：合作不强迫人物接受全部证词 | “strong spine”不直接写成“好父亲”；表情/字幕不证明完全和解 |
| `RDK-07` 天气预告改写冲突 | 先给可读信号与不同人的判断，再让环境变化关闭旧目标、提高共同求生的优先级 | 本地00:37:33–00:37:57、01:18:22–01:18:30、01:37附近；[预告](assets/riddick-2013/detailed-shots/review-beacon-weather-contact-sheet-02.jpg)、[再确认](assets/riddick-2013/detailed-shots/review-fuel-beacon-contact-sheet-03.jpg)、[数量/雨势问答](assets/riddick-2013/detailed-shots/review-sixty-seconds-contact-sheet-02.jpg) | 预警/信与不信/旧计划失效/新优先级表；验收：天气确实改变决定 | 只有变暗/下雨而行动不变时仅算氛围；不继承PB的光伤害或COR的日出规则 |
| `RDK-08` 当前任务与远目标分账 | 给当前危险明确结果，另记关系余波与未完目标；尾声的新信息须连到既有欲望 | 本地01:59:55–02:02:27；[离场与回家](assets/riddick-2013/detailed-shots/review-last-line-contact-sheet-01.jpg)、[权力线尾声](assets/riddick-2013/detailed-shots/review-ending-contact-sheet-04.jpg) | 本段结算/人物关系/远目标三栏；验收：当前兑现与后续问题均可辨 | 不把无结局冒充钩子，不假定所有版本含同一尾声或项目必须续作 |

## 差稿返修与原创试调用

差稿：“暴雨来了，佣兵相信了主角，修好信号后大家拿到燃料，立刻全员回家。”它把天气、信任、通讯、启动、运载与远目标合成一个结果。

最小修复是给一场原创矿站撤离戏四条状态线：警报关闭哪条旧路线；技术员指出能源件为何不兼容；队长同意什么而仍保留何种疑虑；找到能源后还有谁缺乏返程工具。画格分别呈现线索、反驳、协议、结果与剩余缺口，不复制本片人物、装置、生物或场面排列。

静态验收：遮住对白仍可辨人物位置、关键件持有人和出口；只读对白能区分谁知道什么、谁不同意什么。视频/声音小样另按项目实际条件制作，文字方案不记作生成或成片通过。

## 字幕异常与补证顺序

1. 保留918条源cue及字节；cue 800结束于01:34:37.994，801从01:34:37.451开始，重叠0.543秒。网站推广、缺字和译文仍按原号标识，不覆盖修正。
2. 优先连续核对本地00:12:20–00:23、00:37–00:39、01:18–01:20、01:36–01:39、01:46–01:50及01:58–02:03，建立分段版本对应；不能用本表样本差值一键平移全片。
3. 连续确认犬形同伴的首次接近/成长/遇袭、水中捕食者测试、燃料件失窃与回收、Santana/Diaz等人的具体去向和Johns实际回救，补人员/道具终态。
4. 指定唯一音轨，核实实际语言、原声台词、spine意象、雨/生物/通讯音及混音。当前只读了画内文字，不称原声听辨完成。
5. 核实发行版及尾声时间层，保留本地文件独有内容；完整回放后再决定哪些剧情与技法可升级证据等级。

## 来源与原创边界

- [本地元数据](assets/riddick-2013/source-metadata.json)、[原SRT及cue入口](assets/riddick-2013/subtitle-dialogue-anchors.md)、[原时序验证](assets/riddick-2013/subtitle-validation.json)。本轮复测MP4属性、918条cue/时间与旧JSON一致；一致不证明版本匹配。
- [证据目录](assets/riddick-2013/index.md)、[实际阅读页与旧解释更正](assets/riddick-2013/detailed-shots/index.md)、[本轮静帧对照数据](assets/riddick-2013/review-subtitle-comparison.json)。
- 作品身份沿用[AFI Catalog](https://catalog.afi.com/Catalog/moviedetails/69654)与[Universal Pictures](https://www.universalpicturesathome.com/movies/riddick)；公共片长与文件名不认证本地剪辑版。
- 制作示例是原创文字推演；本片的雨/生态、第一部的日蚀/光源和第二部的日出/高热分别核对。人物历史可做有来源的系列对读，不将共用主角当成共用全部世界规则。
