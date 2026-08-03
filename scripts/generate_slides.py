"""Generate the Lab 7 K4 presentation without PowerPoint automation."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".slide_deps"))

from pptx import Presentation
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

CONTENT_PATH = ROOT / "report" / "slide_content.json"
OUTPUT_PATH = ROOT / "report" / "Lab7_K4_Embedding_VectorStore.pptx"

C = {
    "navy": (11, 19, 43),
    "navy2": (21, 35, 64),
    "blue": (37, 99, 235),
    "cyan": (6, 182, 212),
    "green": (16, 185, 129),
    "orange": (245, 158, 11),
    "red": (239, 68, 68),
    "white": (255, 255, 255),
    "ink": (15, 23, 42),
    "muted": (71, 85, 105),
    "light": (248, 250, 252),
    "line": (226, 232, 240),
    "soft_blue": (239, 246, 255),
    "soft_cyan": (236, 254, 255),
    "soft_green": (236, 253, 245),
    "soft_orange": (255, 247, 237),
    "soft_red": (254, 242, 242),
}


def rgb(value):
    return RGBColor(*value)


def pin(value):
    return Inches(value / 72)


def add_box(slide, x, y, w, h, fill, line=None, rounded=True):
    shape_type = (
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE
        if rounded
        else MSO_AUTO_SHAPE_TYPE.RECTANGLE
    )
    shape = slide.shapes.add_shape(shape_type, pin(x), pin(y), pin(w), pin(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(1)
    return shape


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size,
    color,
    bold=False,
    align=PP_ALIGN.LEFT,
    font="Aptos",
    valign=MSO_ANCHOR.TOP,
):
    shape = slide.shapes.add_textbox(pin(x), pin(y), pin(w), pin(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = pin(2)
    frame.margin_right = pin(2)
    frame.margin_top = pin(1)
    frame.margin_bottom = pin(1)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = str(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    return shape


def add_bullets(slide, items, x, y, w, size, color, gap=42):
    for index, item in enumerate(items):
        add_text(
            slide,
            "•  " + str(item),
            x,
            y + index * gap,
            w,
            gap - 3,
            size,
            color,
        )


def add_background(slide, color):
    add_box(slide, 0, 0, 960, 540, color, rounded=False)


def add_header(slide, title, subtitle="", dark=False):
    main = C["white"] if dark else C["ink"]
    sub = (191, 219, 254) if dark else C["muted"]
    add_text(slide, title, 46, 26, 850, 42, 27, main, True)
    if subtitle:
        add_text(slide, subtitle, 48, 68, 850, 25, 13, sub)
    add_box(slide, 46, 96, 64, 5, C["cyan"])


def add_footer(slide, number, footer, dark=False):
    color = (148, 163, 184) if dark else (100, 116, 139)
    add_text(slide, footer, 46, 510, 500, 18, 9, color)
    add_text(
        slide, str(number), 880, 508, 32, 18, 9, color, True, PP_ALIGN.CENTER
    )


def style_cell(cell, text, size, fill, color, bold=False):
    cell.fill.solid()
    cell.fill.fore_color.rgb = rgb(fill)
    cell.margin_left = pin(7)
    cell.margin_right = pin(5)
    cell.margin_top = pin(3)
    cell.margin_bottom = pin(3)
    frame = cell.text_frame
    frame.clear()
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = str(text)
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)


def add_table(slide, headers, rows, x, y, w, h, widths, font_size=11):
    shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), pin(x), pin(y), pin(w), pin(h)
    )
    table = shape.table
    for index, width in enumerate(widths):
        table.columns[index].width = pin(width)
    row_height = pin(h / (len(rows) + 1))
    for row in table.rows:
        row.height = row_height
    for col_index, header in enumerate(headers):
        style_cell(
            table.cell(0, col_index),
            header,
            font_size,
            C["navy2"],
            C["white"],
            True,
        )
    for row_index, row in enumerate(rows, start=1):
        fill = C["white"] if row_index % 2 else C["light"]
        for col_index, value in enumerate(row):
            style_cell(
                table.cell(row_index, col_index),
                value,
                font_size,
                fill,
                C["ink"],
                col_index in {0, 3},
            )
    return shape


def make_deck(content):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    footer = content["deck"]["footer"]

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["navy"])
    add_box(slide, 0, 0, 18, 540, C["cyan"], rounded=False)
    add_box(slide, 790, -70, 260, 260, C["blue"])
    add_box(slide, 835, 350, 180, 180, C["cyan"])
    add_text(
        slide,
        content["deck"]["title"],
        62,
        78,
        710,
        34,
        15,
        (147, 197, 253),
        True,
    )
    add_text(
        slide,
        content["deck"]["subtitle"],
        60,
        122,
        745,
        108,
        37,
        C["white"],
        True,
    )
    add_text(
        slide, content["deck"]["group"], 62, 260, 180, 34, 18, C["cyan"], True
    )
    add_text(
        slide, content["deck"]["members"], 62, 305, 680, 58, 14.5, C["white"]
    )
    add_box(slide, 62, 385, 500, 44, C["navy2"])
    add_text(
        slide,
        content["deck"]["member_note"],
        77,
        396,
        470,
        22,
        11,
        (203, 213, 225),
    )
    add_text(
        slide,
        "Embedding | Chunking | Metadata | Retrieval | Chat",
        62,
        462,
        620,
        25,
        13,
        (148, 163, 184),
    )

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["light"])
    add_header(slide, content["scope"]["title"], content["scope"]["subtitle"])
    metric_colors = [
        C["soft_blue"],
        C["soft_cyan"],
        C["soft_green"],
        C["soft_orange"],
    ]
    for index, metric in enumerate(content["scope"]["metrics"]):
        x = 46 + index * 222
        add_box(slide, x, 120, 198, 76, metric_colors[index])
        add_text(slide, metric[0], x + 14, 130, 170, 30, 22, C["ink"], True)
        add_text(slide, metric[1], x + 14, 163, 170, 20, 11, C["muted"])
    add_box(slide, 46, 220, 520, 264, C["white"], C["line"])
    add_text(
        slide,
        content["scope"]["sources_title"],
        66,
        240,
        450,
        28,
        17,
        C["ink"],
        True,
    )
    add_bullets(
        slide, content["scope"]["sources"], 66, 282, 465, 15, C["muted"], 45
    )
    add_box(slide, 588, 220, 326, 264, C["navy2"])
    add_text(
        slide,
        content["scope"]["categories_title"],
        610,
        241,
        280,
        28,
        17,
        C["white"],
        True,
    )
    category_colors = [C["blue"], C["cyan"], C["green"], C["orange"], C["red"]]
    for index, category in enumerate(content["scope"]["categories"]):
        y = 282 + index * 36
        add_box(slide, 610, y, 14, 14, category_colors[index])
        add_text(slide, category, 638, y - 4, 220, 24, 14, C["white"], True)
    add_footer(slide, 2, footer)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["light"])
    add_header(slide, content["metadata"]["title"], content["metadata"]["subtitle"])
    add_table(
        slide,
        content["metadata"]["headers"],
        content["metadata"]["rows"],
        46,
        125,
        530,
        330,
        [125, 160, 245],
        11,
    )
    add_text(slide, "Retrieval flow", 610, 126, 300, 28, 17, C["ink"], True)
    for index, label in enumerate(content["metadata"]["flow"]):
        y = 166 + index * 58
        fill = (
            C["soft_cyan"]
            if index == 1
            else C["soft_green"]
            if index == 4
            else C["white"]
        )
        line = C["cyan"] if index == 1 else C["green"] if index == 4 else C["line"]
        add_box(slide, 610, y, 278, 38, fill, line)
        add_text(
            slide,
            label,
            624,
            y + 6,
            250,
            22,
            13,
            C["ink"],
            True,
            PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        if index < len(content["metadata"]["flow"]) - 1:
            add_text(
                slide,
                "↓",
                738,
                y + 38,
                24,
                20,
                14,
                C["cyan"],
                True,
                PP_ALIGN.CENTER,
            )
    add_footer(slide, 3, footer)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["navy"])
    add_header(slide, content["quy"]["title"], content["quy"]["strategy"], True)
    add_box(slide, 46, 126, 360, 314, C["navy2"])
    add_text(
        slide,
        content["quy"]["tree_title"],
        68,
        145,
        300,
        26,
        16,
        C["white"],
        True,
    )
    for index, label in enumerate(content["quy"]["tree"]):
        x = 70 + index * 28
        y = 193 + index * 52
        fill = C["blue"] if index == 3 else (30, 64, 98)
        add_box(slide, x, y, 284 - index * 28, 34, fill)
        add_text(
            slide,
            label,
            x + 12,
            y + 6,
            260 - index * 28,
            20,
            12,
            C["white"],
            index == 3,
        )
    add_box(slide, 432, 126, 482, 314, C["white"])
    add_bullets(slide, content["quy"]["bullets"], 454, 153, 432, 14, C["ink"], 52)
    add_box(slide, 454, 369, 438, 48, C["soft_blue"], C["blue"])
    add_text(
        slide,
        content["quy"]["code"],
        466,
        382,
        414,
        22,
        11,
        C["blue"],
        True,
        font="Consolas",
    )
    for index, metric in enumerate(content["quy"]["metrics"]):
        color = C["cyan"] if index == 2 else (203, 213, 225)
        add_text(
            slide,
            metric,
            48 + index * 220,
            462,
            205,
            24,
            13,
            color,
            True,
            PP_ALIGN.CENTER,
        )
    add_footer(slide, 4, footer, True)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["navy"])
    add_header(slide, content["tuyen"]["title"], content["tuyen"]["strategy"], True)
    for index, step in enumerate(content["tuyen"]["steps"]):
        x = 46 + index * 180
        fill = C["orange"] if index == 4 else C["blue"]
        add_box(slide, x, 135, 150, 58, fill)
        add_text(
            slide,
            step,
            x + 8,
            148,
            134,
            30,
            12,
            C["white"],
            True,
            PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        if index < 4:
            add_text(
                slide,
                "→",
                x + 151,
                151,
                28,
                24,
                17,
                C["cyan"],
                True,
                PP_ALIGN.CENTER,
            )
    add_text(
        slide,
        content["tuyen"]["reason"],
        48,
        218,
        860,
        42,
        15,
        (203, 213, 225),
        align=PP_ALIGN.CENTER,
    )
    metric_fills = [C["soft_blue"], C["soft_cyan"], C["soft_green"]]
    for index, metric in enumerate(content["tuyen"]["metrics"]):
        x = 78 + index * 286
        add_box(slide, x, 285, 250, 82, metric_fills[index])
        add_text(
            slide,
            metric[0],
            x + 10,
            296,
            230,
            30,
            23,
            C["ink"],
            True,
            PP_ALIGN.CENTER,
        )
        add_text(
            slide,
            metric[1],
            x + 10,
            331,
            230,
            20,
            11,
            C["muted"],
            align=PP_ALIGN.CENTER,
        )
    add_box(slide, 78, 392, 392, 64, (6, 78, 59))
    add_text(
        slide,
        content["tuyen"]["strength_label"] + "  " + content["tuyen"]["strength"],
        94,
        405,
        360,
        40,
        12,
        C["white"],
        True,
    )
    add_box(slide, 490, 392, 392, 64, (120, 53, 15))
    add_text(
        slide,
        content["tuyen"]["limit_label"] + "  " + content["tuyen"]["limit"],
        506,
        405,
        360,
        40,
        12,
        C["white"],
        True,
    )
    add_footer(slide, 5, footer, True)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["light"])
    add_header(
        slide, content["comparison"]["title"], content["comparison"]["subtitle"]
    )
    add_table(
        slide,
        content["comparison"]["headers"],
        content["comparison"]["rows"],
        40,
        130,
        880,
        274,
        [180, 82, 92, 72, 88, 366],
        10.5,
    )
    add_box(slide, 40, 428, 880, 52, C["soft_orange"], C["orange"])
    add_text(
        slide,
        content["comparison"]["warning"],
        58,
        441,
        844,
        27,
        12,
        (154, 52, 18),
        True,
        PP_ALIGN.CENTER,
    )
    add_footer(slide, 6, footer)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["light"])
    add_header(slide, content["filter"]["title"], content["filter"]["query"])
    add_box(slide, 46, 130, 396, 230, C["soft_red"], (252, 165, 165))
    add_text(
        slide,
        content["filter"]["before_title"],
        68,
        150,
        250,
        25,
        16,
        C["red"],
        True,
    )
    add_text(
        slide,
        content["filter"]["before_count"],
        68,
        184,
        250,
        38,
        25,
        C["ink"],
        True,
    )
    add_bullets(
        slide, content["filter"]["before_items"], 68, 236, 300, 13, C["muted"], 34
    )
    add_text(
        slide, "→", 454, 220, 52, 46, 30, C["cyan"], True, PP_ALIGN.CENTER
    )
    add_box(slide, 518, 130, 396, 230, C["soft_green"], (110, 231, 183))
    add_text(
        slide,
        content["filter"]["after_title"],
        540,
        150,
        330,
        25,
        16,
        C["green"],
        True,
    )
    add_text(
        slide,
        content["filter"]["after_count"],
        540,
        184,
        250,
        38,
        25,
        C["ink"],
        True,
    )
    add_bullets(
        slide, content["filter"]["after_items"], 540, 236, 300, 13, C["muted"], 34
    )
    add_box(slide, 46, 382, 868, 50, C["soft_blue"], C["blue"])
    add_text(
        slide,
        content["filter"]["finding"],
        62,
        392,
        836,
        30,
        12,
        C["blue"],
        True,
        PP_ALIGN.CENTER,
    )
    add_box(slide, 46, 445, 868, 45, C["soft_orange"], C["orange"])
    add_text(
        slide,
        content["filter"]["recall"],
        62,
        454,
        836,
        28,
        11,
        (154, 52, 18),
        True,
        PP_ALIGN.CENTER,
    )
    add_footer(slide, 7, footer)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["navy"])
    add_header(slide, content["failure"]["title"], content["failure"]["query"], True)
    add_box(slide, 46, 130, 410, 232, (69, 10, 10), (248, 113, 113))
    add_text(
        slide,
        content["failure"]["wrong_title"],
        66,
        150,
        365,
        22,
        12,
        (252, 165, 165),
        True,
    )
    add_text(
        slide,
        content["failure"]["wrong_doc"],
        66,
        184,
        365,
        20,
        11,
        (203, 213, 225),
        font="Consolas",
    )
    add_text(
        slide,
        content["failure"]["wrong_entity"],
        66,
        220,
        365,
        30,
        22,
        C["white"],
        True,
    )
    add_text(
        slide,
        content["failure"]["wrong_value"],
        66,
        262,
        365,
        32,
        20,
        (254, 202, 202),
        True,
    )
    add_text(
        slide,
        content["failure"]["wrong_score"],
        66,
        314,
        365,
        20,
        11,
        (203, 213, 225),
    )
    add_box(slide, 504, 130, 410, 232, (6, 78, 59), (110, 231, 183))
    add_text(
        slide,
        content["failure"]["gold_title"],
        524,
        150,
        365,
        22,
        12,
        (110, 231, 183),
        True,
    )
    add_text(
        slide,
        content["failure"]["gold_doc"],
        524,
        184,
        365,
        20,
        11,
        (203, 213, 225),
        font="Consolas",
    )
    add_text(
        slide,
        content["failure"]["gold_entity"],
        524,
        220,
        365,
        30,
        22,
        C["white"],
        True,
    )
    add_text(
        slide,
        content["failure"]["gold_value"],
        524,
        262,
        365,
        32,
        20,
        (167, 243, 208),
        True,
    )
    add_box(slide, 46, 383, 868, 46, C["navy2"])
    add_text(
        slide,
        content["failure"]["lesson"],
        60,
        392,
        840,
        28,
        12,
        C["white"],
        True,
        PP_ALIGN.CENTER,
    )
    for index, fix in enumerate(content["failure"]["fixes"]):
        x = 48 + index * 220
        add_box(slide, x, 449, 202, 38, (30, 64, 98))
        add_text(
            slide,
            fix,
            x + 6,
            456,
            190,
            22,
            11,
            C["cyan"],
            True,
            PP_ALIGN.CENTER,
        )
    add_footer(slide, 8, footer, True)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["navy"])
    add_header(slide, content["demo"]["title"], content["demo"]["subtitle"], True)
    add_box(slide, 46, 130, 500, 310, (2, 6, 23), (51, 65, 85))
    add_box(slide, 46, 130, 500, 28, (30, 41, 59))
    for index, color in enumerate([C["red"], C["orange"], C["green"]]):
        add_box(slide, 62 + index * 16, 139, 10, 10, color)
    add_text(
        slide,
        content["demo"]["terminal_title"],
        128,
        136,
        280,
        16,
        9,
        (148, 163, 184),
    )
    add_text(
        slide,
        content["demo"]["command"],
        68,
        176,
        452,
        88,
        13,
        (110, 231, 183),
        font="Consolas",
    )
    add_text(
        slide,
        content["demo"]["sample_user"],
        68,
        275,
        452,
        22,
        13,
        C["cyan"],
        True,
        font="Consolas",
    )
    add_text(
        slide,
        content["demo"]["sample_answer"],
        68,
        304,
        452,
        56,
        12,
        C["white"],
        font="Consolas",
    )
    add_text(
        slide,
        content["demo"]["sample_source"],
        68,
        376,
        452,
        23,
        11,
        (110, 231, 183),
        True,
        font="Consolas",
    )
    add_text(
        slide,
        content["demo"]["prompt"],
        68,
        408,
        452,
        22,
        12,
        C["cyan"],
        True,
    )
    add_box(slide, 570, 130, 344, 310, C["white"])
    add_text(
        slide,
        content["demo"]["check_title"],
        594,
        151,
        296,
        28,
        17,
        C["ink"],
        True,
    )
    add_bullets(
        slide, content["demo"]["checks"], 594, 196, 286, 12, C["muted"], 42
    )
    add_box(slide, 46, 458, 868, 35, (120, 53, 15))
    add_text(
        slide,
        content["demo"]["note"],
        62,
        465,
        836,
        21,
        10.5,
        C["white"],
        True,
        PP_ALIGN.CENTER,
    )
    add_footer(slide, 9, footer, True)

    slide = prs.slides.add_slide(blank)
    add_background(slide, C["light"])
    add_header(slide, content["qa"]["title"], content["qa"]["subtitle"])
    card_colors = [C["soft_blue"], C["soft_cyan"], C["soft_orange"]]
    line_colors = [C["blue"], C["cyan"], C["orange"]]
    for index, card in enumerate(content["qa"]["cards"]):
        x = 46 + index * 292
        add_box(slide, x, 134, 268, 198, card_colors[index], line_colors[index])
        add_text(slide, card[0], x + 16, 153, 236, 46, 16, C["ink"], True)
        add_text(slide, card[1], x + 16, 215, 236, 92, 13, C["muted"])
    add_box(slide, 46, 358, 852, 50, C["navy2"])
    add_text(
        slide,
        content["qa"]["takeaway"],
        62,
        369,
        820,
        28,
        13,
        C["white"],
        True,
        PP_ALIGN.CENTER,
    )
    add_text(
        slide,
        content["qa"]["closing"],
        70,
        440,
        820,
        44,
        20,
        C["blue"],
        True,
        PP_ALIGN.CENTER,
    )
    add_footer(slide, 10, footer)
    return prs


def main() -> int:
    content = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    presentation = make_deck(content)
    presentation.save(OUTPUT_PATH)
    check = Presentation(OUTPUT_PATH)
    if len(check.slides) != 10:
        raise RuntimeError(f"Expected 10 slides, found {len(check.slides)}")
    print(f"Created: {OUTPUT_PATH}")
    print(f"Slides: {len(check.slides)}")
    print(f"Size: {OUTPUT_PATH.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
