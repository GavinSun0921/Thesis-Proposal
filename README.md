# 博士学位论文开题报告

暂定题目：**不完备观测下表征几何与运动的连续时间世界模型研究**。当前写作口径更新于 2026-12-07。

本课题研究如何从不完备观测构建连续时间世界模型，用同一状态表征场景的几何与运动，支持观测区间内的状态读出、随新观测到达的递推更新及观测区间外的有限时域外推。验证依托公开可获取的数据，采用方法比较、状态消融、更新分析和误差校准；概念例子与图中机制示意用于说明研究内容，不构成特定应用任务或数据采集承诺。

## 当前阅读与源码入口

- [当前报告 PDF](latex/build/main.pdf)
- [主文件](latex/main.tex)
- [第一部分：研究依据](latex/chapters/01-basis.tex)
- [第二部分：研究内容与科学问题](latex/chapters/02-content.tex)
- [第三部分：研究方案、验证与计划](latex/chapters/03-plan.tex)
- [第四部分：参考文献](latex/chapters/04-references.tex)

## 当前结构

第一部分按选题依据、研究现状和前期积累组织。研究现状围绕世界模型、几何与运动的连续时间表征、不完备观测下的状态更新与外推三个专题展开；保留世界模型和四维动态表征的发展脉络图，年度数量趋势并入图内，统计口径见[统计说明](docs/literature_stats/README.md)。前期积累介绍 CoFuse4D 的连续时间四维重建方法和实验结果。

第二部分包含总体目标、四项研究内容和四个科学问题。[总体研究框架图](latex/figures/chapters/ch02-content/research-framework/figure.pdf)用箭头标出可辨识的运动、联合状态及预测起点在问题之间的联系，每列给出相应的研究内容、检验设计和判断依据。

第三部分以同一连续时间状态连接恢复、联合读出、递推更新和外推。总体技术路线区分内插、更新和外推所使用的观测；验证表逐项列明控制条件、比较变量和判断依据，研究进度与预期创新点据此安排。

参考文献在第一部分集中引用，列表置于报告末尾并按首次引用顺序生成。文献表由正文实际引用生成。发表状态、数据来源及历史核查见[引文核查记录](docs/reference_audit.md)。

## 写作与图件

- [当前写作约定](docs/proposal_content_plan.md)
- [活动图件登记表](latex/figures/manifest.json)
- [图件目录与路径规范](latex/figures/README.md)
- [图内字体与字号记录](docs/figure_typography_audit.md)
- 旧版方案讨论：[连续时间表征](docs/continuous_time_representation.md)、[空间归属](docs/structured_spatial_representation.md)、[结构关系变化](docs/topology_change_representation.md)、[动作条件预测](docs/action_conditioned_interaction.md)及[旧版待研究问题](docs/third_part_open_questions.md)

活动图件按章节和语义 ID 收纳于 `latex/figures/chapters/{ch01-basis,ch02-content,ch03-plan}/`，共 20 项登记图件，其中正文当前使用 13 张，其余图件保留源文件和导出件，由[图件登记表](latex/figures/manifest.json)列明。各项按实际情况保留可用图源、依赖素材及 PDF/PNG 导出；主报告的当前图件以清单中的 `included` 状态和正文引用为准。

总体技术路线当前图源是 [`diagram.svg`](latex/figures/chapters/ch03-plan/overall-technical-route/diagram.svg)，配套 PDF 位于同一语义目录。图件引用统一使用项目内相对路径；SVG 中的图片资源内嵌保存，正常编译不依赖本机临时目录或网络资源。

## 编译

在项目根目录运行：

```sh
./scripts/build.sh
```

运行 `./scripts/build.sh` 会生成 `latex/build/main.pdf`，盲审状态由 `latex/main.tex` 中的开关决定。编辑器主文件选择 `latex/main.tex`。日常编译只读取项目内保存的图源和导出件，无需联网下载素材或重新导出 SVG。

`output/` 保存正式发布版：[20261207v7](output/main-20261207v7.pdf)、[20261207v6](output/main-20261207v6.pdf)、[20261204v5](output/main-20261204v5.pdf) 及其[盲审版](output/main-20261204v5-blind.pdf)、[20261101v4 盲审版](output/main-20261101v4-blind.pdf)、[20261101v3](output/main-20261101v3.pdf) 及其[盲审版](output/main-20261101v3-blind.pdf)，以及历史版本 [20261030v2](output/main-20261030v2.pdf) 和 [20261028v1](output/main-20261028v1.pdf)；v1、v2 分别对应同名 Git 标签。后续正式版本沿用 `main-YYYYMMDDvN.pdf` 命名；临时预览和候选构建放在本地 `tmp/`，不提交。当前阅读版以 `latex/build/main.pdf` 为准，默认编译不会覆盖正式发布版。

## 文件范围

`latex/` 维护正文及当前活动图件，图源、依赖素材和导出件按章节与语义 ID 放在 `latex/figures/chapters/`，以 `latex/figures/manifest.json` 为登记入口。`docs/` 维护当前写作约定、研究讨论和文献核查记录，`scripts/` 提供编译与统计入口。学校模板与参考材料保留在本地 `材料/`，不提交到版本控制。文献检索的原始响应、逐条大表和过程预览可由脚本重新生成，只在本地保留；当前入库的是年度统计、纳入清单、核查记录及汇总清单。`latex/build/` 只将当前阅读版 `main.pdf` 纳入版本控制，其余编译中间文件由 `.gitignore` 排除。`output/` 保存正式发布版，`tmp/` 用于可清理的临时检查文件。
