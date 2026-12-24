# 高校课程与学习能力数据集

这个数据集可以用来对照不同高校的课程安排，研究同一学习目标有哪些可选的准备路径。数据来自已有研究项目《中国学校教育知识空间》，本仓库发布其中与统计、回归、计算机和金融分析相关的部分。版本 v1.0.0，2026 年 12 月 24 日。

[查看 JSON](learning-data.json) · [下载固定版本](https://raw.githubusercontent.com/Lqint/university-learning-data/v1.0.0/learning-data.json) · [文件校验值](SHA256SUMS) · [引用信息](CITATION.cff)

## 课程安排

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

## 能力与学习路径

61 个能力节点覆盖回归与最小二乘、概率、向量、算法及其前置基础。56 条候选路径来自研究设计，尚未通过学习者实测。以独立拟合过原点直线（`skill:L17`）为例，求导、投影、配方法各对应一条候选路径。完成任一路线都可尝试目标任务，无需先学完三种方法。

学校和课程标准提供参照词及课程安排。能力名称与路径由研究项目整理，未获学校认定。课程出现在培养方案中不能证明个人学过或掌握了它。文件不含个人记录、题库原文、职业要求、课程与能力的自动映射或推荐程序。

## 数据结构

`learning-data.json` 使用 UTF-8。所有代码和标识符均为字符串，请保留前导零。

| 数组 | 关联与字段 |
|---|---|
| `plans` | 以 `plan_id` 区分培养方案。`institution` 是高校，`school` 是院系，`cohort` 保留方案版本或适用年级。`local_code`、`local_title` 是校内专业代码和名称。 |
| `courses` | `plan_id` 关联方案。`course_id` 在不同方案间可重复（共 104 个不同 ID），须用 `plan_id` 和 `course_id` 共同定位一条记录。`local_code` 是课号，`course` 是课名，`module` 是课程组，`credits` 是学分。`suggested_term` 保留原学期，`semester` 统一为第 1 至 8 学期，秋季为奇数、春季为偶数。 |
| `abilities` | `id` 标识能力，`strand` 为主题，`name` 为可观察表现。`reference_term` 和 `track` 分别标注参考原词及其教育阶段。 |
| `routes` | `route` 为路径编号，`target` 和 `prerequisites` 引用能力 ID。同一行的前置项需同时满足，同一目标的多行表示可选路径。没有记录表示本版未列路径。 |
| `sources` | 10 份参考资料。`source` 对应这里的 `id`，`locator` 在各记录中标注页码或模块位置。这里的 `sha256` 是项目采集时的原文件摘要，`downloaded_utc` 为采集时间。网页可能更新。 |

## 来源与引用

上游快照 `6218df48a47be5e608b2fc6175327a88cafff441`。课程来自 institution_plans、plan_modules 和 plan_courses，能力与候选关系来自 abilities 和 learning_routes。筛选目标能力后，递归保留所有已列出的前置节点和替代路径。原始资料清单来自 sources/manifest.csv，发布时逐份校验了保存的原件摘要。仓库仅提供整理后的数据与来源链接。

> Lqint（2026）. 高校课程与学习能力数据集（v1.0.0）. https://github.com/Lqint/university-learning-data/tree/v1.0.0

本项目有权许可的整理成果和文档按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 开放。使用时请标注作者、版本、来源链接、许可和所作修改。第三方原始资料的权利由各自权利人保留，详见 [LICENSE](LICENSE)。
