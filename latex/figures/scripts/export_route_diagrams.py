#!/usr/bin/env python3
"""Export and validate the four detailed route diagrams in Chapter 3.

The supplied route diagrams use Chromium for SVG/CSS rendering. Legacy
font-managed route diagrams use CairoSVG. Run from the repository root with:

    python3 latex/figures/scripts/export_route_diagrams.py
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

FIGURES = Path(__file__).resolve().parents[1]
NS = {"svg": "http://www.w3.org/2000/svg"}
ROUTES = {
    "continuous-time-route": "chapters/ch03-plan/continuous-time-route",
    "object-consistency-route": "chapters/ch03-plan/object-consistency-route",
    "topology-change-route": "chapters/ch03-plan/topology-change-route",
    "action-response-route": "chapters/ch03-plan/action-response-route",
}
STEMS = tuple(ROUTES)
CANVAS = "0 0 2160 1140"
PDF_PAGE_SIZE = (1620.0, 855.0)
LABELS = './/svg:g[@data-figure-label="true"]'
FONT_POLICY = "SimSun / SimHei / Times New Roman / Computer Modern"
TYPOGRAPHY = {
    "heading": (50, "heading"),
    "body": (44, "body"),
    "legend": (40, "body"),
    "band-label": (46, "heading"),
    "band-text": (44, "body"),
}
FIG12_TYPOGRAPHY = {
    "heading": (44, "heading"),
    "body": (34, "body"),
    "legend": (30, "body"),
    "band-label": (40, "heading"),
    "band-text": (34, "body"),
}


def label_roles(group):
    return Counter(label.get("data-route-role") for label in group.findall(LABELS, NS))


def validate_route(root, source):
    from figure_fonts import font_runs

    if root.get("viewBox") != CANVAS or root.get("data-font-policy") != FONT_POLICY:
        raise SystemExit(f"Unexpected canvas or font policy in {source}")
    nodes = root.findall(".//svg:g[@data-route-node]", NS)
    if not nodes:
        raise SystemExit(f"Missing method nodes in {source}")
    for node in nodes:
        kind = node.get("data-route-node")
        roles = label_roles(node)
        if kind not in {"input", "process", "decision", "result"}:
            raise SystemExit(f"Unexpected node kind in {source}: {kind}")
        if roles["heading"] != 1 or roles["body"] > 2 or set(roles) - {"heading", "body"}:
            raise SystemExit(f"Expected one heading and up to two body labels in {source}: {roles}")

    links = root.findall(".//svg:g[@data-route-link]", NS)
    if not links or any(link.get("data-route-link") not in {"flow", "evidence"} for link in links):
        raise SystemExit(f"Expected flow or evidence links in {source}")
    bands = root.findall(".//svg:g[@data-route-band]", NS)
    if Counter(band.get("data-route-band") for band in bands) != {"out": 1, "check": 1}:
        raise SystemExit(f"Expected output and verification bands in {source}")
    for band in bands:
        if label_roles(band) != {"band-label": 1, "band-text": 1}:
            raise SystemExit(f"Expected one label and one description in the {band.get('data-route-band')} band in {source}")

    grouped_labels = {label for group in nodes + bands for label in group.findall(LABELS, NS)}
    labels = root.findall(LABELS, NS)
    for label in labels:
        if label not in grouped_labels and label.get("data-route-role") not in {"heading", "legend"}:
            raise SystemExit(f"Expected a heading or legend outside a node or band in {source}")
    checked_text = set()
    sizes = set()
    for label in labels:
        typography = FIG12_TYPOGRAPHY if source.parent.name == "continuous-time-route" else TYPOGRAPHY
        size, font_role = typography[label.get("data-route-role")]
        description = label.get("aria-label", "")
        if (float(label.get("font-size", 0)) != size or
                label.get("data-font-role") != font_role or not description.strip()):
            raise SystemExit(f"Invalid {font_role} label in {source}: {description}")
        runs = label.findall(".//svg:text", NS)
        if not runs:
            raise SystemExit(f"Missing editable label text in {source}: {description}")
        for run in runs:
            expected_fonts = {family for _, family in font_runs(run.text or "", font_role == "heading")}
            if float(run.get("font-size", 0)) != size or expected_fonts != {run.get("font-family")}:
                raise SystemExit(f"Unexpected text style in {source}: {description}")
            checked_text.add(run)
            sizes.add(float(size))
    if checked_text != set(root.findall(".//svg:text", NS)):
        raise SystemExit(f"Found text outside the route labels in {source}")
    return len(labels), sorted(sizes)


def export_browser_svg(root, source, target):
    # Chrome's print engine honors the SVG's CSS font stack (including CJK
    # fallback) and preserves vector paths and text in the PDF.
    width, height = (root.get(key, "") for key in ("width", "height"))
    if not all(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", v) and float(v) > 0 for v in (width, height)):
        raise ValueError(f"Expected positive numeric SVG dimensions in {source}")
    labels = root.findall(".//svg:text", NS)
    if not labels:
        raise ValueError(f"Expected editable text in {source}")
    styles = "\n".join(style.text or "" for style in root.findall(".//svg:style", NS))
    sizes = {float(size) for size in re.findall(r"font-size:\s*([\d.]+)px\b", styles)}
    sizes.update(float(label.get("font-size")) for label in labels if label.get("font-size"))
    chrome = os.environ.get("CHROME_BIN") or next(
        (path for cmd in ("chromium", "google-chrome") if (path := shutil.which(cmd))),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    if not Path(chrome).is_file() and not shutil.which(chrome):
        raise ValueError("Chrome/Chromium is required for route SVG export; set CHROME_BIN to its executable")
    with tempfile.TemporaryDirectory(prefix="route-svg-") as scratch:
        work = Path(scratch)
        page = work / "route.html"
        page.write_text(
            '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
            f'<style>@page{{size:{width}px {height}px;margin:0}} html,body{{margin:0}}'
            f'img{{display:block;width:{width}px;height:{height}px}}</style>'
            f'<img src="{escape(source.resolve().as_uri(), quote=True)}" alt=""></html>',
            encoding="utf-8",
        )
        generated = work / "figure.pdf"
        subprocess.run([
            chrome, "--headless", "--disable-background-networking", "--no-pdf-header-footer",
            f"--user-data-dir={work / 'profile'}", f"--print-to-pdf={generated}", page.as_uri(),
        ], check=True, capture_output=True, timeout=60)
        if not generated.is_file() or not generated.read_bytes().startswith(b"%PDF-"):
            raise ValueError(f"Chrome did not produce a PDF for {source}")
        shutil.copyfile(generated, target)
    return len(labels), sorted(sizes)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", action="append", choices=STEMS)
    args = parser.parse_args()
    manifest_path = FIGURES / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    records = []
    for stem in STEMS:
        if args.only and stem not in args.only:
            continue
        figure_dir = FIGURES / ROUTES[stem]
        source = figure_dir / "diagram.svg"
        target = figure_dir / "figure.pdf"
        data = source.read_bytes()
        root = ET.fromstring(data)
        if root.get("data-font-policy"):
            from figure_fonts import export_svg

            label_count, font_sizes = validate_route(root, source)
            export_svg(source, target, page_size=PDF_PAGE_SIZE)
        else:
            label_count, font_sizes = export_browser_svg(root, source, target)
        record = {
            "source": str(source.relative_to(FIGURES)),
            "output": str(target.relative_to(FIGURES)),
            "text_blocks": label_count,
            "font_sizes_px": font_sizes,
            "source_sha256": hashlib.sha256(data).hexdigest(),
            "output_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        }
        manifest["figures"]["ch03." + stem].update(record)
        records.append(record)
        print(json.dumps(record, ensure_ascii=False))
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"Exported {len(records)} detailed route diagram(s).")


if __name__ == "__main__":
    main()
