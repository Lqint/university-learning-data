# 从知识点到研究问题

[下载固定版本](https://raw.githubusercontent.com/Lqint/university-learning-data/v1.3.0/frontiers.json.gz) 后解压为 UTF-8 JSON。原图谱与院校专业文件保持不变。可从 `space.json.gz` 的 `p[i][0]` 查 `points`，也可以从 `campus.json.gz` 的研究生专业 `m[i][0]` 查 `majors`。两条路径汇入同一组 `peaks`。没有直接关联时，保留原知识点和学习路线，勿自动用同名条目替代。

## 一次查询

在仓库根目录运行以下示例，查询面板数据固定效应模型关联的问题和近期论文。

```python
import gzip, json
with gzip.open("frontiers.json.gz", "rt", encoding="utf8") as f:
    data = json.load(f)
for key in data["points"]["pc:econ.panel-fix"]["peaks"]:
    peak = data["peaks"][key]
    print(key, peak["question"])
    for wid in (peak["reading"]["current"] + peak["reading"]["recent"])[:2]:
        paper = data["works"][wid]
        print(paper["year"], paper["title"], "https://doi.org/" + paper["doi"])
```

三个专题共享 OpenAlex 主题 [T10845](https://openalex.org/T10845)。读者可以只选择一个专题。原图谱里的两个“双重差分法”条目保留各自身份，这里使用研究生计量经济学课程的 `ph:97dfc898d23bd7fb830ca74b`。另设三个 `ext:did:*` 补充概念，分别表示事件时间、处理强度、平行趋势。

| 问题 ID | 研究问题 | 示例文献 |
|---|---|---|
| `peak:did:event` | 政策错峰实施时，怎样估计实施前后各期的政策效应？ | [事件研究](https://doi.org/10.1093/restud/rdae007) · [局部投影](https://doi.org/10.1002/jae.70000) |
| `peak:did:dose` | 政策强度连续变化时，如何解释不同剂量之间的效应差异？ | [多期双重差分背景](https://doi.org/10.1016/j.jeconom.2020.12.001) · [连续处理](https://doi.org/10.1257/aer.20240137) |
| `peak:did:parallel` | 允许平行趋势发生多大偏离，原结论才会改变？ | [敏感性分析](https://doi.org/10.1093/restud/rdad018) · [偏离基准](https://doi.org/10.1017/pan.2026.10074) · [复现资料](https://doi.org/10.7910/DVN/NSBY2L) |

## 字段和关系

| 字段 | 含义 |
|---|---|
| `meta` | 版本、输入摘要、采集时间、年份轴、覆盖和缺口。与 [frontiers-summary.json](../frontiers-summary.json) 一致。 |
| `majors[pg:代码]` | 专业名称、门类、问题 ID 列表。184 个研究生专业均保留，19 个为空。共 557 条专业关联。 |
| `points[原始ID]` | 直接关联的 380 个节点及问题 ID 列表。152 个分义词条、81 个课内原词、147 个单元候选。原始学段、来源与定位仍以 `space.p` 为准。 |
| `peaks[问题ID]` | `name`、`question`、`topic`、`majors`、`points`、`extensions`、`selection`、`reading`。`related` 可选，列出相邻方法的阅读材料。 |
| `extensions` | 本版补充的概念，独立命名，未分配原图谱 ID。 |
| `topics[T编号]` | OpenAlex 英文名称、领域、子领域编号、前八个关键词、逐年数量和趋势。`subfields[编号]` 给出对应分母。 |
| `works[W编号]` | DOI、标题、前四位作者及作者总数、来源、日期、语言、主题、采集时被引次数、开放获取标记、样本批次和专题补采标记。少数来源可为空。`replication_doi` 为可选的复现资料链接。 |
| `citations[引用方W编号]` | 被引用论文的 W 编号列表。只保留双方均在样本内的边。未列出表示没有检索到样本内引用。 |

学习地图可把问题作为山峰，把 `points` 视为可通往问题的相关知识。学习顺序和掌握程度由原图谱与个人测评决定。多个相关知识点不意味着必须全部掌握，也不要按被引量生成难度。专业匹配、中文问题和节点选择经 AI 辅助整理，未经逐条专家审定。候选节点在展示中应保留候选身份。

## 选样和证据

从 4,516 个 OpenAlex 主题中选取 195 个，对照 84 个子领域。按研究生专业语境选择知识点，核对名称与 ID 后把映射固定在 [seeds.tsv](seeds.tsv)。前四列为主题数字编号、专业代码、短名和问题，后面依次为题名表达式、节点名称和节点 ID。专业代码按字符串读取，保留前导零。题名规则采用 Python 正则表达式，忽略大小写。专题细分与 DOI 见 [build.py](build.py) 和 [collect.py](collect.py)。

- 限定 OpenAlex 主主题、`type:article`、有 DOI、未标撤稿。每主题按采集时被引量降序抽取 2000–2023 年最多 25 条，2024–2025 年最多 35 条，2026 年至 12 月 23 日最多 25 条。对初筛命中较少的 8 个主题，按 OpenAlex 英语标记补采较早及近年各最多 100 条。另按 8 个 DOI 补查计量研究。剔除缺首位作者、异常 DOI、部分勘误和过短题名等记录，按 OpenAlex ID 与 DOI 去重。
- `works` 保存整个主题样本。可按 `work.topic` 查同主题论文。`reading` 是更小的阅读候选集。`selection=title` 表示题名匹配，每个时段按被引量分别保留至多 4、5、4 条。`selection=doi` 表示围绕三个细分问题指定的论文。`earlier`、`recent`、`current` 分别对应上述三个时段。较早论文可以提供方法背景，主题相近也可能只覆盖问题的一部分。
- 采样偏向较早发表、高被引和英文题名的论文。OpenAlex 的年份可能与纸刊卷期不同。`article` 类型也可能包含综述、会议文章等，不保证同行评议。开放获取标记不授予全文转载权。数据包不含摘要、全文、作者联系方式或个人学习记录。
- `citations` 来自 OpenAlex 的 `referenced_works`。论文网络允许不连通，边数与 `cited_by` 不同。出处可通过 `https://openalex.org/{W编号}` 或 `https://doi.org/{doi}` 核对。[查询清单](queries.json.gz) 按批次保存 927 个请求的公开 URL 和实际 UTC 时间。数据来自 [OpenAlex](https://developers.openalex.org/)，元数据沿用 CC0。整理成果许可见 [LICENSE](../LICENSE)。

## 怎样判读升温

年度统计独立于阅读样本。在相同 DOI、文章类型、非撤稿条件下，分别对主主题和主主题所属子领域按年计数。`annual` 与 `meta.years` 对齐，涵盖 2017–2026 年。最后一年是不完整年度，不进入以下比较。

设 A、B 为主题在 2020–2022、2023–2025 年的发文合计，M、N 是相应子领域的同期合计。`base=A`，`recent=B`，`share_ratio=(B/N)/(A/M)`。判定使用未舍入的值。

| trend | 判定 |
|---|---|
| `small` | 任一窗口主题少于 30 篇或缺少分母，优先判为样本不足 |
| `rising` | B ≥ 1.2A，且占比比值 ≥ 1.1 |
| `falling` | B ≤ 0.8A，且占比比值 ≤ 0.9 |
| `mixed` | 其余情形 |

阈值是本版的探索性规则。主题趋势受收录与分类变化影响。三个双重差分问题共用大主题背景，缺乏单独的增长统计。趋势不能用于认定具体结论已成立或预测研究价值。

## 验证、建索引和重采

下载整个版本后，可在仓库根目录离线运行。仅需 Python 3.10 以上标准库。索引按需在 `research/frontier.sqlite` 生成，再次运行会更新该派生索引。

```sh
python -B research/verify.py
python -B research/index_db.py
```

```sql
SELECT peak, question, year, doi FROM learning_evidence
WHERE point = 'pc:econ.panel-fix' AND peak LIKE 'peak:did:%'
ORDER BY peak, year;
```

有原始图谱的维护者可以给验证脚本传入 `--graph 路径`，以只读方式逐条核验 75,860 个 ID 和名称。

如需重新请求 OpenAlex，请在单独的仓库副本中运行。检查 [API 配额](https://developers.openalex.org/api-reference/authentication)，遇到限流可保留缓存，等待额度恢复后继续。本版使用 Python 3.12 和 requests 2.31.0。

```sh
cd research
python -m pip install requests
python collect.py topics
python collect.py works
python collect.py supplement
python collect.py focus
python build.py
python verify.py
```

采集使用发布时的主题目录数量作为检查条件。若上游分类变化，应重新核查目录、主题 ID 和映射后再生成新版本。新结果在 `research/` 下，覆盖该副本的查询清单，不改根目录的数据包。上游会更新收录、被引量及作者信息，重采结果可能变化。要复用发布时的精确数据，请使用固定标签的压缩包和 [SHA256SUMS](../SHA256SUMS)。原始响应缓存未分发。
