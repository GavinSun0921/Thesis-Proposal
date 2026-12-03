# Figure Manager

`manage_figures.py` checks the figure manifest and the TeX dependency graph, prints an inventory, and supports explicit, per-ID exports. Its default mode is read-only and requires only Python 3's standard library:

```sh
python3 -B latex/figures/scripts/manage_figures.py
python3 -B latex/figures/scripts/manage_figures.py --inventory
python3 -B latex/figures/scripts/manage_figures.py --list
```

`--check` verifies every declared source, output, preview, and asset directory; verifies `source_sha256`, `output_sha256`, and per-file `asset_sha256` fields when present; parses each active SVG and reports external resource references; and walks TeX inputs from `latex/main.tex`. TeX comments are stripped, and local `\foreach` lists are expanded when collecting graphic references. The check enforces 15 included manifest entries, confirms their outputs or in-report TikZ source are reachable, and fails if active figures still depend on paths outside the chapter-scoped figure tree. Two additional data-flow figures are retained in the manifest with `included: false` until they are cited by the report. `--inventory` prints compact JSON and writes no files.

## Export

The four detailed route SVGs require Chrome/Chromium and a CJK font from the SVG's CSS font stack. Other font-managed SVG exports require CairoSVG in the Python environment running the command and a discoverable system Cairo library. These dependencies are unnecessary for read-only checks and normal report builds, which use the saved PDFs.

Export is never implicit. Use one manifest ID, optionally with `--dry-run`:

```sh
python3 -B latex/figures/scripts/manage_figures.py --export ch01.reconstruction-timeline --dry-run
python3 -B latex/figures/scripts/manage_figures.py --export ch03.continuous-time-route
python3 -B latex/figures/scripts/manage_figures.py --export ch01.psvla-method
python3 -B latex/figures/scripts/manage_figures.py --export ch01.cofuse4d-temporal-reconstruction
python3 -B latex/figures/scripts/manage_figures.py --export ch03.object-consistency-data-flow
python3 -B latex/figures/scripts/manage_figures.py --export ch03.action-response-data-flow
```

Font-managed figure exports use SimSun for Chinese text, SimHei for Chinese headings, Times New Roman for Latin text and numbers, and the report's default Computer Modern math fonts for outlined mathematical expressions. The machine running these exports must have the three text font families installed and fontconfig's `fc-match` available. Before writing a PDF, `figure_fonts.py` verifies that each requested family resolves to that family; missing fonts or a missing checker cause an explicit error instead of silent Cairo fallback.

Configured backends:

- Font-managed SVG figures use CairoSVG through `figure_fonts.py`, preserving the existing PDF page size when replacing it. The manager requires the saved PDF for these general SVG exports; if it is absent, restore it before exporting. Page dimensions are not yet stored separately in the manifest. The helper can take an explicit `page_size`; without one or an existing target PDF it uses the SVG canvas size.
- The four detailed route diagrams use Chrome/Chromium to print their SVG canvas directly to vector PDF, honoring their CSS font stack. Set `CHROME_BIN` if Chrome/Chromium is not detected. To regenerate both the PDFs and the manifest hashes, run `python3 -B latex/figures/scripts/export_route_diagrams.py`.
- PS-VLA uses XeLaTeX with the adjacent standalone and font configuration files. The CoFuse4D temporal reconstruction figure uses XeLaTeX with its standalone diagram source and local image assets.

The report includes the CoFuse4D manuscript figures and spacecraft infographic as saved PDFs. Their sources are maintained in the CoFuse4D paper repository and PowerPoint, respectively.

An explicit export replaces only that figure's declared PDF. It does not render previews, download material, or update the manifest; the manifest owner must update any recorded hashes after reviewing an export. Export dependencies are loaded only for the selected backend. No export command is run by `--check`, `--inventory`, or `--list`.
