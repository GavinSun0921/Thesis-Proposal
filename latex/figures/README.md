# 插图工程

正文当前使用 **13 张图**，图源路径和校验值登记在 `manifest.json` 中。表中同时列出保留供后续使用的图件。

## 目录与命名

```text
figures/
├── chapters/
│   ├── ch01-basis/       # 第一部分：正文 7 张图，另保留 2 张旧版图件
│   ├── ch02-content/     # 第二部分：研究内容，1 张图
│   └── ch03-plan/        # 第三部分：正文 5 张图，另保留 5 张旧版图件
├── scripts/             # 现用检查、导出脚本
├── manifest.json        # 活跃图源、导出物、校验值
└── README.md            # 目录规范与构建说明
```

每图一个稳定英文语义目录，不把自动图号或临时版本名作为正式文件名。可编辑源按图登记为 `diagram.svg`、`diagram.tex` 或 `figure.pptx`；`figure.pdf` / `figure.png` 是正文输入；`assets/` 仅放该图必要的原始素材。临时预览放在仓库根目录的 `tmp/`，不纳入版本控制。

清单中的路径相对于 `latex/figures/`，正文中的图件路径相对于 `latex/`，Markdown 链接相对于所在文档。统一使用 `/` 分隔路径；图源、输出及素材都放在同一图件目录内。SVG 中的图片须内嵌，不引用本机绝对路径、外部文件或网络资源。

| 章节 | 当前图号 | 稳定目录 | 编辑源 / 正文输入 |
| --- | --- | --- | --- |
| 1.1 | 1 | [world-model-loop](chapters/ch01-basis/world-model-loop/) | `diagram.svg` / `figure.pdf` |
| 1.1 | 2 | [spacecraft-maintenance](chapters/ch01-basis/spacecraft-maintenance/) | `figure.pptx` / `figure.pdf`（内嵌 NASA 原始照片，可调整裁切；文字可编辑，曲线为矢量图形） |
| 1.2.1 | 3 | [world-model-evolution](chapters/ch01-basis/world-model-evolution/) | `diagram.svg` / `figure.pdf` |
| 1.2.2 | 4 | [reconstruction-timeline](chapters/ch01-basis/reconstruction-timeline/) | `diagram.svg` / `figure.pdf` |
| 1.2.3 | 未入文 | [action-learning-timeline](chapters/ch01-basis/action-learning-timeline/) | `diagram.svg` / `figure.pdf` |
| 1.3 | 5 | [cofuse4d-method](chapters/ch01-basis/cofuse4d-method/) | CoFuse4D 论文稿方法图 `figure.pdf` |
| 1.3 | 6 | [cofuse4d-novel-view](chapters/ch01-basis/cofuse4d-novel-view/) | CoFuse4D 论文稿新视角对比 `figure.pdf` |
| 1.3 | 7 | [cofuse4d-temporal-reconstruction](chapters/ch01-basis/cofuse4d-temporal-reconstruction/) | `diagram.tex` / `figure.pdf`，原始帧和渲染图位于 `assets/` |
| 旧版 | 未入文 | [psvla-method](chapters/ch01-basis/psvla-method/) | `diagram.tex` / 已保存的 `figure.pdf` |
| 2.2 | 8 | [research-framework](chapters/ch02-content/research-framework/) | `diagram.svg` / `figure.pdf` |
| 3.3 | 9 | [overall-technical-route](chapters/ch03-plan/overall-technical-route/) | `diagram.svg` / `figure.pdf` |
| 3.3.1 | 10 | [continuous-time-route](chapters/ch03-plan/continuous-time-route/) | `diagram.svg` / `figure.pdf` |
| 3.3.2 | 11 | [joint-state-route](chapters/ch03-plan/joint-state-route/) | `diagram.svg` / `figure.pdf` |
| 3.3.3 | 12 | [streaming-update-route](chapters/ch03-plan/streaming-update-route/) | `diagram.svg` / `figure.pdf` |
| 3.3.4 | 13 | [finite-horizon-route](chapters/ch03-plan/finite-horizon-route/) | `diagram.svg` / `figure.pdf` |
| 旧版 | 未入文 | [object-consistency-route](chapters/ch03-plan/object-consistency-route/) | `diagram.svg` / `figure.pdf` |
| 旧版 | 未入文 | [object-consistency-data-flow](chapters/ch03-plan/object-consistency-data-flow/) | `diagram.tex` / `figure.pdf` |
| 旧版 | 未入文 | [topology-change-route](chapters/ch03-plan/topology-change-route/) | `diagram.svg` / `figure.pdf` |
| 旧版 | 未入文 | [action-response-route](chapters/ch03-plan/action-response-route/) | `diagram.svg` / `figure.pdf` |
| 旧版 | 未入文 | [action-response-data-flow](chapters/ch03-plan/action-response-data-flow/) | `diagram.tex` / `figure.pdf`，实拍帧位于 `assets/` |

图号由 LaTeX 自动编号；目录名和 manifest ID 不随图号变化。

## 检查与构建

从仓库根目录运行：

```sh
python3 latex/figures/scripts/manage_figures.py --check
python3 latex/figures/scripts/manage_figures.py --inventory
./scripts/build.sh
```

图件管理器检查活跃依赖、清单文件及校验值。正常编译使用本地保存的 PDF/PNG 图件。绘图脚本的可用命令及保留限制见 [scripts/README.md](scripts/README.md)。

[路线 SVG 导出器](scripts/export_route_diagrams.py)可用 Chrome/Chromium 导出当前的连续时间状态恢复路线图及三张旧版分项图，并刷新清单校验值。可用下列命令单独导出状态恢复路线图。

```sh
python3 -B latex/figures/scripts/export_route_diagrams.py --only continuous-time-route
```

导出环境需有 Chrome/Chromium 和 SVG 字体栈中的中文字体；可通过 `CHROME_BIN` 指定浏览器可执行文件。

图件导出仅用于显式更新，不随报告构建自动运行。总体技术路线、联合状态、递推更新及外推路线可由管理器按 ID 使用 `scripts/figure_fonts.py` 与 CairoSVG 导出。该流程中普通中文使用 SimSun、标题中文使用 SimHei，西文及数字使用 Times New Roman，需路径化的公式采用与正文一致的 Computer Modern 数学字族。CairoSVG 导出前核验三种文字字体的实际匹配结果。为保留现有 PDF 页面尺寸，管理器导出通用 SVG 时须保留原 `figure.pdf`；复核导出件后更新清单校验值。

## 素材来源与审查范围

图 2 上排为 NASA 约翰逊航天中心发布的 STS-125 第五次出舱活动照片（2009-05-18）。三个局部依次裁自 [S125-E-009591](https://images.nasa.gov/details/s125e009591)、[S125-E-009595](https://images.nasa.gov/details/s125e009595)、[S125-E-009859](https://images.nasa.gov/details/s125e009859)；最左全景来自第三张原片。时刻取自原片 EXIF 的 `DateTimeOriginal`。黄框标出观察区域；下排位置曲线和预测区间为自绘示意，不是从照片测得的轨迹。

CoFuse4D 方法图取自论文仓库 `paper` 子仓库提交 `9d923e8` 的 `fig/method_overview.pdf`，轮盘新视角图来自 `figures/wheel_qualitative.pdf`。图 7 使用 CoFuse4D 演示稿第 7 页的六张原始图像，裁切区域沿用演示稿，LPIPS 对照补充材料图 S5 的 `2_00251`。闭环图的 11 张插图内嵌于 SVG。清单中的 PDF 是正文输入。

动作条件交互数据流示意图的两张实拍帧来自 [PhysTwin 推绳序列](https://jianghanxiao.github.io/phystwin-web/src/videos/combine_rendering/single_push_rope_1/0_combine.mp4)，从答辩稿第 18 页的内嵌素材提取。节点、关系图和未来轨迹为本报告的方案示意。

字体/字号审查见[当前图内文字调查](../../docs/figure_typography_audit.md)。重点检查最终排入正文后的大小，而非只看 SVG 里的 px：版心宽 156 mm；图 1、2 使用 0.98 倍版心宽；PDF 点和 TeX 点之间有约 0.4% 的差异。数学上下标不作为普通中文标签小字计入同一阈值。

## 清理

图件目录只保存当前清单登记的图源、正文导出件及必要素材。新增或移动图件时同步更新正文引用、清单路径与校验值，并运行上述检查。临时预览、隔离构建和缓存可清理；正式报告版本由根目录的 `output/` 管理。
