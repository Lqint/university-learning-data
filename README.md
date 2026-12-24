# 高校课程与学习能力数据集

## v1.3.0（2026-12-24）

新增研究问题、论文和知识点之间的关联。学习者可以从同一个知识点走向多个研究问题。例如从“固定效应模型（面板数据）”可以继续探索动态政策效应、连续处理效应，或平行趋势与稳健性。每个问题都有较早和近期的阅读候选。引文只表示论文之间的引用关系。

**下载**　[研究数据包，约 2.3 MiB](https://raw.githubusercontent.com/Lqint/university-learning-data/v1.3.0/frontiers.json.gz) · [统计与未覆盖专业](frontiers-summary.json) · [问题、专业和知识点对照表](research/seeds.tsv) · [数据说明、查询和复现](research/README.md) · [SHA256SUMS](SHA256SUMS)

| 内容 | 数量 |
|---|---:|
| OpenAlex 主题 / 研究问题 | 195 / 198 |
| 论文元数据 / 进入问题阅读列表的论文 | 17,679 / 2,523 |
| 样本内有向引用 | 34,589 |
| 已关联的原图谱知识点 / 知识点与问题的连接 | 380 / 551 |
| 已关联的研究生专业 / 专业总数 | 165 / 184 |

本版按主题分时段抽样，出版日期截至 2026-12-23。年度趋势使用独立的 OpenAlex 分组统计。48 个主题达到本版的升温阈值，另 147 个信号未达阈值或方向不一致。主题热度、论文被引量和学习难度分别处理。专业映射及阅读候选含 AI 辅助整理，仍需学科审阅。未覆盖专业保留空列表。

原有数据文件与 v1.2.0 逐字节一致。引用时请注明 Lqint（2026），《高校课程与学习能力数据集》[v1.3.0](https://github.com/Lqint/university-learning-data/tree/v1.3.0)，[CC BY 4.0](LICENSE)，并说明改动。论文元数据来自 [OpenAlex](https://openalex.org/)，沿用 CC0。引用具体论文时请使用原作者和 DOI。

## v1.2.0（2026-12-24）

本版新增按节点 ID 查询的中文释义表。原有四个数据文件与 v1.1.0 逐字节一致，可单独升级释义表。数据遵循 [CC BY 4.0](LICENSE)。

**下载**　[glossary.json（UTF-8，固定版本）](https://raw.githubusercontent.com/Lqint/university-learning-data/v1.2.0/glossary.json) · [glossary.json.gz（相同内容，gzip 压缩）](https://raw.githubusercontent.com/Lqint/university-learning-data/v1.2.0/glossary.json.gz) · [SHA256SUMS](SHA256SUMS)

引用本版时请注明 Lqint（2026），《高校课程与学习能力数据集》[v1.2.0](https://github.com/Lqint/university-learning-data/tree/v1.2.0)，并说明所作修改。

### 查询节点释义

顶层是对象，键取自 `space.p`、`space.a` 或 `tech` 每行的第一个字段。保留 ID 前缀，避免同名、跨学科词义混淆。每项的 `name` 保留原始名称，`text` 是可展示的中文说明，`kind` 标明内容类型。

| kind | 节点数 | 内容 |
|---|---:|---|
| original | 11,662 | 原分义词条，逐字保留自 `space.p[i][10]` |
| explanation | 546 | 结合学科语境补写的词语释义 |
| topic | 888 | 技工教学主题、课程活动或标题的导读 |
| skill | 36 | 回归、最小二乘与算法相关的能力说明 |

共 13,132 个 ID。新增 1,470 个 ID 对应 329 个不同名称，包括不同专业或层级下的同名条目。新增说明由 AI 辅助编写，未经逐条专家审定。原始资料的出处和定位仍在旧表中，不能将补写内容当作原资料引文。候选短语仍保留其原有核验状态。

将 JSON 下载到应用的本地静态资源目录后，可按下例读取。离线构建也可直接在打包时导入。

```js
const response = await fetch('./glossary.json')
if (!response.ok) throw new Error('释义表加载失败')
const glossary = await response.json()
const entry = glossary['ph:046a257ef457425d0e8a9b77']
console.log(entry?.name, entry?.text) // 证券组合前沿
```

正文用 `glossary[node.id]?.text`，推荐原因和出处单独展示。查不到 ID 时可隐藏释义栏，保留原有来源信息。请勿用采集备注代替释义。

**核验范围**　使用知途当前规划器、默认初始状态和 36 个预设职业目标，核心领域路线共命中 178/178 个去重节点。扩展到含技工职业的 370 个目标后，核心路线覆盖 631/1,784 个去重节点，余下 1,153 个为技工教学主题。此处只统计上述路线，切换测评结果、选择自定义目标和浏览路线外地图会遇到其他节点。全库的候选短语、字形、外语词形和教学主题尚未全部配释义。

## v1.1.0 基础数据（2026-12-24）

Lqint/university-learning-data 2026-12-24 中国学校教育知识空间结构化快照：全量知识点、关系、能力、候选学习路线，院校专业与课程记录，以及技工教学主题。数据按 CC BY 4.0 开放，仅覆盖本项目有权许可的原创整理成果；第三方原始资料的权利由各自权利人保留。

文件（相对链接）：

- [space.json.gz](space.json.gz)：知识空间快照（`p` / `r` / `a` / `l` / `b`）
- [campus.json.gz](campus.json.gz)：院校、专业、课程、职业与认定课（`u` / `m` / `e` / `c` / `j` / `k` / `p`）
- [tech.json.gz](tech.json.gz)：技工教学主题（7853 行）
- [learning-data.json](learning-data.json)：v1.0.0 原样本，保留不变
- [SHA256SUMS](SHA256SUMS) · [CITATION.cff](CITATION.cff) · [LICENSE](LICENSE)

引用：Lqint（2026）. 高校课程与学习能力数据集（v1.1.0）. https://github.com/Lqint/university-learning-data/tree/v1.1.0

下列三个基础数据包使用 gzip 压缩的 UTF-8 JSON，解压后按下方数组下标读取。所有标识符、代码均为字符串，请保留前导零。院校、课程与认定记录是历史版本，不代表当前招生与开课。

### 数据字典

`space.json.gz`

| 数组 | 行数 | 字段（按下标） |
|---|---:|---|
| `p` | 75860 | ID, 名称, 领域, 层次, 类型, 上下文, 阶段, 来源, 定位, 计数, 备注 |
| `r` | 12587 | 起点, 关系, 终点, 说明 |
| `a` | 168 | 能力ID, 名称, 主题, 参考词, 阶段, 来源, 定位 |
| `l` | 143 | 目标, 前置ID数组, 路径编号 |
| `b` | 128 | 能力ID, 知识ID |

`campus.json.gz`

| 数组 | 行数 | 字段（按下标） |
|---|---:|---|
| `u` | 27452 | 校ID, 校名, 省, 市, 层次, 年 |
| `m` | 2935 | 专业ID, 名称, 门类, 类别, 轨道, 代码 |
| `e` | 93139 | 学校, 专业, 专业ID, 版本, 性质, 来源, 校内代码, 记录ID |
| `c` | 98883 | 记录ID, 课程模块, 学期, 学分 |
| `j` | 1878 | 职业, 专业名 |
| `k` | 16989 | 学校, 认定课, 类别, 年 |
| `p` | 38723 | 专业ID, 平台课程, 类别 |

`tech.json.gz`：顶层数组 7853 行，字段为 [主题ID, 标题, 专业ID, 分级代码, 来源, 定位, 职业数组, 预留数组]；同名分级可重复。

## 原 v1.0.0 样本（保留，`6218df4` 仅适用于它）

这个数据集可以用来对照不同高校的课程安排，研究同一学习目标有哪些可选的准备路径。数据来自已有研究项目《中国学校教育知识空间》，本仓库发布其中与统计、回归、计算机和金融分析相关的部分。版本 v1.0.0，2026 年 12 月 24 日。

[查看 JSON](learning-data.json) · [下载固定版本](https://raw.githubusercontent.com/Lqint/university-learning-data/v1.0.0/learning-data.json) · [文件校验值](SHA256SUMS) · [引用信息](CITATION.cff)

### 课程安排

共 216 条方案内课程记录。同一门课在不同培养方案下分别计数。以金融学为例，广州航海学院 2025 版把计量经济学列在第 5 学期，上海交通大学 2026 级把它列在第 2 学年春季。两份方案的适用年份不同，比较时应保留版本信息。

| 学校 | 版本 | 校内专业名 | 入选条数 | 原始资料 |
|---|---|---|---:|---|
| 广州航海学院 | 2025版 | 金融学 | 16 | [gzmtu25](https://www.gzmtu.edu.cn/__local/F/D5/40/E2410399D96D861C98EF74FF98D_8458229A_E8CF5F.pdf) |
| 广州航海学院 | 2025版 | 计算机科学与技术 | 19 | [gzmtu25](https://www.gzmtu.edu.cn/__local/F/D5/40/E2410399D96D861C98EF74FF98D_8458229A_E8CF5F.pdf) |
| 上海交通大学 | 2026级 | 大数据管理与应用(大数据和商务管理) | 52 | [sjtu26-001](https://mentor.sjtu.edu.cn/jwc/plans/view/4E34B035069DFFC8E065F8163EE1DCCC/?list_grade=2026&list_college=&list_keyword=&list_page=1) |
| 上海交通大学 | 2026级 | 金融学 | 52 | [sjtu26-004](https://mentor.sjtu.edu.cn/jwc/plans/view/4E34B0350051FFC8E065F8163EE1DCCC/?list_grade=2026&list_college=&list_keyword=&list_page=1) |
| 上海交通大学 | 2026级 | 经济学 | 52 | [sjtu26-008](https://mentor.sjtu.edu.cn/jwc/plans/view/4E34B0350352FFC8E065F8163EE1DCCC/?list_grade=2026&list_college=&list_keyword=&list_page=1) |
| 上海交通大学 | 2026级 | 计算机科学与技术 | 25 | [sjtu26-091](https://mentor.sjtu.edu.cn/jwc/plans/view/4E34A4CBEA26FFC1E065F8163EE1DCCC/?list_grade=2026&list_college=&list_keyword=&list_page=4) |

课程按名称中的数学、统计、经济金融、程序设计、数据分析和机器学习等关键词筛选。此处只保留部分课程，选修组可能缺项。请查阅校方原文判断毕业要求、实际开课和选课资格。校内专业代码按来源保留，尤其是上海交通大学金融学、经济学的代码，不能直接当作全国目录代码使用。

### 能力与学习路径

61 个能力节点覆盖回归与最小二乘、概率、向量、算法及其前置基础。56 条候选路径来自研究设计，尚未通过学习者实测。以独立拟合过原点直线（`skill:L17`）为例，求导、投影、配方法各对应一条候选路径。完成任一路线都可尝试目标任务，无需先学完三种方法。

学校和课程标准提供参照词及课程安排。能力名称与路径由研究项目整理，未获学校认定。课程出现在培养方案中不能证明个人学过或掌握了它。文件不含个人记录、题库原文、职业要求、课程与能力的自动映射或推荐程序。

### 数据结构（v1.0.0 样本）

`learning-data.json` 使用 UTF-8。所有代码和标识符均为字符串，请保留前导零。

| 数组 | 关联与字段 |
|---|---|
| `plans` | 以 `plan_id` 区分培养方案。`institution` 是高校，`school` 是院系，`cohort` 保留方案版本或适用年级。`local_code`、`local_title` 是校内专业代码和名称。 |
| `courses` | `plan_id` 关联方案。`course_id` 在不同方案间可重复（共 104 个不同 ID），须用 `plan_id` 和 `course_id` 共同定位一条记录。`local_code` 是课号，`course` 是课名，`module` 是课程组，`credits` 是学分。`suggested_term` 保留原学期，`semester` 统一为第 1 至 8 学期，秋季为奇数、春季为偶数。 |
| `abilities` | `id` 标识能力，`strand` 为主题，`name` 为可观察表现。`reference_term` 和 `track` 分别标注参考原词及其教育阶段。 |
| `routes` | `route` 为路径编号，`target` 和 `prerequisites` 引用能力 ID。同一行的前置项需同时满足，同一目标的多行表示可选路径。没有记录表示本版未列路径。 |
| `sources` | 10 份参考资料。`source` 对应这里的 `id`，`locator` 在各记录中标注页码或模块位置。这里的 `sha256` 是项目采集时的原文件摘要，`downloaded_utc` 为采集时间。网页可能更新。 |

### 来源与引用（v1.0.0 样本）

上游快照 `6218df48a47be5e608b2fc6175327a88cafff441`。课程来自 institution_plans、plan_modules 和 plan_courses，能力与候选关系来自 abilities 和 learning_routes。筛选目标能力后，递归保留所有已列出的前置节点和替代路径。原始资料清单来自 sources/manifest.csv，发布时逐份校验了保存的原件摘要。仓库仅提供整理后的数据与来源链接。

> Lqint（2026）. 高校课程与学习能力数据集（v1.0.0）. https://github.com/Lqint/university-learning-data/tree/v1.0.0

本项目有权许可的整理成果和文档按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 开放。使用时请标注作者、版本、来源链接、许可和所作修改。第三方原始资料的权利由各自权利人保留，详见 [LICENSE](LICENSE)。
