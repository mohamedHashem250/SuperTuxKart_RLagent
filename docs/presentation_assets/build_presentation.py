"""Build a nine-slide project presentation from the verified race setup."""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[2]
REPORT_ASSETS = ROOT / "docs" / "report_assets"
OUT = ROOT / "docs" / "SuperTuxKart_RL_Presentation.pptx"
SW, SH = 13.333, 7.5
NAVY = "14263C"
DEEP = "0B1727"
BLUE = "246D9A"
TEAL = "1EA5AF"
GOLD = "F2B94B"
PINK = "D86C94"
INK = "172A3D"
MUTED = "557083"
PALE = "F0F6F8"
WHITE = "FFFFFF"
FONT = "Aptos"
FONT_DISPLAY = "Aptos Display"


def color(value):
    return RGBColor.from_string(value)


def text(slide, x, y, w, h, content, size=20, color_hex=INK, bold=False,
         font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_before = p.space_after = Pt(0)
    run = p.add_run()
    run.text = content
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color(color_hex)
    return shape


def rect(slide, x, y, w, h, fill, line=None, rounded=False):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    if line:
        shape.line.color.rgb = color(line)
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    if rounded:
        shape.adjustments[0] = 0.10
    return shape


def circle(slide, x, y, d, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y),
                                   Inches(d), Inches(d))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.fill.background()
    return shape


def line(slide, x1, y1, x2, y2, stroke=TEAL, width=2.5):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),
                                      Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color(stroke)
    conn.line.width = Pt(width)
    return conn


def arrow(slide, x1, y1, x2, y2, stroke=TEAL):
    line(slide, x1, y1, x2, y2, stroke, 3)
    head = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(x2 - 0.10),
                                  Inches(y2 - 0.09), Inches(0.18), Inches(0.18))
    head.fill.solid()
    head.fill.fore_color.rgb = color(stroke)
    head.line.fill.background()


def image_cover(slide, path, x, y, w, h):
    with Image.open(path) as img:
        iw, ih = img.size
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                   Inches(w), Inches(h))
    source_ratio = iw / ih
    target_ratio = w / h
    if source_ratio > target_ratio:
        crop = (1 - target_ratio / source_ratio) / 2
        pic.crop_left = pic.crop_right = crop
    else:
        crop = (1 - source_ratio / target_ratio) / 2
        pic.crop_top = pic.crop_bottom = crop
    return pic


def small_label(slide, x, y, label, accent=TEAL, text_color=MUTED):
    rect(slide, x, y + 0.03, 0.07, 0.16, accent)
    text(slide, x + 0.18, y, 4.6, 0.3, label.upper(), 11, text_color, True)


def standard(slide, number, section, heading, sub=None):
    rect(slide, 0, 0, SW, SH, WHITE)
    rect(slide, 0, 0, SW, 0.10, NAVY)
    small_label(slide, 0.65, 0.34, section)
    text(slide, 0.65, 0.79, 12.0, 0.65, heading, 30, INK, True, FONT_DISPLAY)
    if sub:
        text(slide, 0.67, 1.43, 11.9, 0.48, sub, 15, MUTED)
    line(slide, 0.65, 7.14, 12.7, 7.14, "CEDBE3", 1)
    text(slide, 0.65, 7.2, 5.0, 0.2, "SUPERTUXKART  /  REINFORCEMENT LEARNING",
         8, MUTED, True)
    text(slide, 12.0, 7.18, 0.66, 0.22, f"{number:02d} / 09", 9, MUTED,
         align=PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, title, body, accent=TEAL, fill=PALE):
    rect(slide, x, y, w, h, fill, rounded=True)
    rect(slide, x, y, 0.07, h, accent)
    text(slide, x + 0.24, y + 0.20, w - 0.45, 0.42, title, 17, INK, True)
    text(slide, x + 0.24, y + 0.69, w - 0.45, h - 0.78, body, 13.5, MUTED)


def slide1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, SW, SH, NAVY)
    image_cover(slide, ROOT / "images" / "abyss_image.png", 5.55, 0, 7.78, 7.5)
    rect(slide, 0, 0, 5.72, 7.5, NAVY)
    rect(slide, 5.65, 0, 0.10, 7.5, TEAL)
    small_label(slide, 0.7, 0.75, "game AI project", GOLD, WHITE)
    text(slide, 0.7, 1.34, 4.55, 2.35,
         "Learning to\nrace in\nSuperTuxKart", 39, WHITE, True, FONT_DISPLAY)
    rect(slide, 0.7, 4.34, 0.72, 0.06, GOLD)
    text(slide, 0.7, 4.75, 4.45, 1.0,
         "A PPO agent steering Tux against two AI opponents on an underwater course.",
         19, "DDEAF0")
    text(slide, 0.7, 6.8, 4.7, 0.3, "RACE  •  LEARN  •  EVALUATE",
         11, GOLD, True)
    return slide


def slide2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 2, "the game", "One lap. Three karts. One finish line.",
             "The dashboard calls the race “USA”; the playable course is SuperTuxKart’s Abyss track.")
    image_cover(slide, REPORT_ASSETS / "abyss_scene.png", 5.9, 2.08, 6.75, 4.48)
    rect(slide, 6.12, 6.16, 6.25, 0.38, NAVY)
    text(slide, 6.28, 6.22, 5.85, 0.22,
         "Tux on the underwater Abyss track", 10, WHITE, True)
    card(slide, 0.66, 2.11, 4.70, 1.18, "RL Agent · Tux",
         "The red kart under PPO control.", GOLD)
    card(slide, 0.66, 3.47, 4.70, 1.18, "Nolok + Sara",
         "Two AI opponents on the same course.", TEAL)
    card(slide, 0.66, 4.83, 4.70, 1.18, "Objective",
         "Finish the single lap in first place.", PINK)
    return slide


def slide3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 3, "racing challenge", "Fast decisions in a crowded world",
             "Progress depends on staying on the route while coping with hazards and rivals.")
    image_cover(slide, ROOT / "images" / "stk_image.png", 6.76, 2.08, 5.89, 4.70)
    rect(slide, 7.03, 6.30, 5.35, 0.36, NAVY)
    text(slide, 7.17, 6.36, 5.0, 0.20, "Tux near a wall after leaving the racing line", 10, WHITE, True)
    card(slide, 0.66, 2.09, 5.54, 1.28, "01  Track geometry",
         "Bends and boundaries demand continuous steering.", TEAL)
    card(slide, 0.66, 3.60, 5.54, 1.28, "02  Obstacles",
         "Bananas and walls can interrupt forward progress.", GOLD)
    card(slide, 0.66, 5.11, 5.54, 1.28, "03  Moving opponents",
         "Nolok and Sara can pass the RL kart.", PINK)
    return slide


def slide4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 4, "agent architecture", "The game and policy form a feedback loop",
             "The controller receives numbers from the simulator; the game image is for viewers.")
    stages = [
        (0.69, "GAME WORLD", "Abyss + 3 karts", NAVY),
        (3.78, "OBSERVATION", "46 values", BLUE),
        (6.87, "PPO POLICY", "MlpPolicy", NAVY),
        (9.96, "ACTION", "Throttle + steer", BLUE),
    ]
    for x, heading, detail, fill in stages:
        rect(slide, x, 2.47, 2.68, 1.54, fill, rounded=True)
        text(slide, x + 0.12, 2.83, 2.44, 0.32, heading, 16, WHITE, True,
             align=PP_ALIGN.CENTER)
        text(slide, x + 0.12, 3.28, 2.44, 0.30, detail, 12, "E5F0F5",
             align=PP_ALIGN.CENTER)
    for x in (3.40, 6.49, 9.58):
        arrow(slide, x, 3.22, x + 0.30, 3.22)
    line(slide, 11.30, 4.02, 11.30, 5.28)
    line(slide, 11.30, 5.28, 2.02, 5.28)
    arrow(slide, 2.02, 5.28, 2.02, 4.10)
    rect(slide, 4.53, 4.87, 4.25, 0.83, "DDECF0", rounded=True)
    text(slide, 4.75, 5.10, 3.81, 0.29,
         "Reward + next observation", 16, NAVY, True,
         align=PP_ALIGN.CENTER)
    text(slide, 1.04, 6.32, 11.26, 0.37,
         "One policy decision → one simulator step → new state and reward → repeat.",
         16, INK, align=PP_ALIGN.CENTER)
    return slide


def slide5(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 5, "environment design", "What the agent sees, does and earns",
             "The policy uses eight feature groups, packed into a 46-value vector.")
    rect(slide, 0.67, 2.06, 6.95, 3.32, PALE, rounded=True)
    small_label(slide, 0.94, 2.27, "state  /  observation")
    rows = [
        ("Motion", "velocity, max_steer_angle"),
        ("Track center", "center_path_distance, center_path"),
        ("Orientation", "front"),
        ("Upcoming route", "paths_start, paths_end, paths_width"),
    ]
    for i, (label, value) in enumerate(rows):
        y = 2.75 + i * 0.60
        text(slide, 0.97, y, 1.66, 0.30, label, 13, INK, True)
        text(slide, 2.78, y, 4.55, 0.30, value, 13, MUTED)
        if i < len(rows) - 1:
            line(slide, 0.96, y + 0.43, 7.29, y + 0.43, "D6E4E9", 1)
    rect(slide, 7.84, 2.06, 4.83, 3.32, NAVY, rounded=True)
    text(slide, 8.16, 2.31, 3.85, 0.32, "ACTION  /  2 CONTROLS",
         12, GOLD, True)
    text(slide, 8.16, 2.92, 4.02, 0.43, "Acceleration", 19, WHITE, True)
    text(slide, 8.16, 3.36, 3.93, 0.32, "0  →  1", 15, "CDE3E9")
    text(slide, 8.16, 4.08, 3.93, 0.43, "Steering", 19, WHITE, True)
    text(slide, 8.16, 4.51, 3.93, 0.32, "−1  →  +1", 15, "CDE3E9")
    rect(slide, 0.67, 5.69, 12.0, 0.89, "E4F1F1", rounded=True)
    text(slide, 0.98, 5.87, 11.38, 0.29,
         "REWARD   rₜ = (dₜ − dₜ₋₁)/10 + (1 − pₜ/3)(3 + 7fₜ) − 0.1 + 10fₜ",
         18, NAVY, True)
    text(slide, 0.96, 6.70, 11.5, 0.25,
         "d: track progress   ·   p: race rank   ·   f: finish flag.  No direct opponent or obstacle coordinates enter the policy.",
         10.5, MUTED)
    return slide


def slide6(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 6, "the rl model", "PPO improves control without drastic jumps",
             "A multilayer perceptron chooses continuous controls; PPO updates it after each rollout.")
    rect(slide, 0.67, 2.07, 5.69, 3.65, NAVY, rounded=True)
    small_label(slide, 0.99, 2.39, "core idea", GOLD, WHITE)
    text(slide, 0.99, 2.96, 4.94, 0.49, "Compare new and old policies", 19,
         WHITE, True)
    text(slide, 0.99, 3.61, 5.01, 0.86,
         "Lclip = E[min(rA, clip(r, 1−ε, 1+ε)A)]", 19, GOLD, True)
    text(slide, 0.99, 4.70, 4.98, 0.72,
         "The clipped objective limits the size of each policy change.",
         15, "DDEAF0")
    steps = [
        ("01", "Collect", "2,048 race steps"),
        ("02", "Estimate", "Returns and advantages"),
        ("03", "Optimize", "10 epochs, minibatches"),
        ("04", "Repeat", "Use the new controller"),
    ]
    for i, (num, label, detail) in enumerate(steps):
        y = 2.14 + i * 1.06
        circle(slide, 7.01, y, 0.53, TEAL if i < 3 else GOLD)
        text(slide, 7.01, y + 0.13, 0.53, 0.20, num, 11, WHITE if i < 3 else NAVY,
             True, align=PP_ALIGN.CENTER)
        text(slide, 7.73, y - 0.02, 4.55, 0.34, label, 19, INK, True)
        text(slide, 7.73, y + 0.39, 4.55, 0.32, detail, 13, MUTED)
        if i < 3:
            line(slide, 7.28, y + 0.55, 7.28, y + 1.02, "B8D8DE", 2)
    text(slide, 0.74, 6.34, 11.9, 0.30,
         "In code: Stable-Baselines3 PPO with MlpPolicy; actions are clipped to the kart’s valid ranges.",
         13, MUTED)
    return slide


def slide7(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 7, "training", "The agent learns from repeated races",
             "train.py creates a fresh PPO model and updates it from its own driving experience.")
    labels = [
        ("RESET", "Start a three-kart race"),
        ("COLLECT", "Gather states, actions and rewards"),
        ("UPDATE", "Run PPO optimization"),
        ("REPEAT", "Continue to target steps"),
        ("SAVE", "Write my_model.zip"),
    ]
    for i, (heading, detail) in enumerate(labels):
        x = 0.70 + i * 2.54
        circle(slide, x, 2.34, 0.58, TEAL if i < 4 else GOLD)
        text(slide, x, 2.50, 0.58, 0.22, str(i + 1), 13,
             WHITE if i < 4 else NAVY, True, align=PP_ALIGN.CENTER)
        text(slide, x - 0.04, 3.13, 2.30, 0.32, heading, 16, INK, True)
        text(slide, x - 0.04, 3.56, 2.18, 0.85, detail, 13, MUTED)
        if i < 4:
            arrow(slide, x + 0.73, 2.64, x + 2.22, 2.64, "B2D1D9")
    rect(slide, 0.68, 4.87, 12.0, 1.19, PALE, rounded=True)
    facts = [("250k", "target steps"), ("2,048", "steps / rollout"),
             ("64", "batch size"), ("0.99", "discount γ")]
    for i, (value, label) in enumerate(facts):
        x = 0.95 + i * 3.0
        text(slide, x, 5.04, 2.55, 0.41, value, 22, NAVY, True)
        text(slide, x, 5.52, 2.55, 0.28, label, 11, MUTED)
    text(slide, 0.74, 6.34, 11.8, 0.38,
         "Live terminal progress: current reward, rank, speed, steering and distance every 10 s or 100 steps.",
         13, MUTED)
    return slide


def slide8(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 8, "testing", "Watch the trained policy drive",
             "test_pretrained_ppo.py loads the bundled checkpoint and predicts deterministic actions.")
    image_cover(slide, REPORT_ASSETS / "race_dashboard.png", 0.67, 2.12, 8.62, 3.95)
    card(slide, 9.55, 2.12, 3.10, 1.12, "Same race setup",
         "One lap · three karts", TEAL)
    card(slide, 9.55, 3.41, 3.10, 1.12, "RL-centered view",
         "Camera follows Tux", GOLD)
    card(slide, 9.55, 4.70, 3.10, 1.12, "No learning",
         "Weights stay fixed", PINK)
    text(slide, 0.74, 6.31, 11.7, 0.38,
         "The side panel shows map position, distance to finish, speed, steering and rival gaps.",
         14, MUTED)
    return slide


def slide9(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    standard(slide, 9, "observed results", "The same policy can win—or finish behind",
             "Two deterministic one-lap races on easy AI, using the bundled pretrained checkpoint.")
    rect(slide, 0.68, 2.08, 5.78, 3.50, "E6F3F0", rounded=True)
    rect(slide, 6.87, 2.08, 5.78, 3.50, "F8EDF0", rounded=True)
    small_label(slide, 1.03, 2.39, "seed 1  /  win", TEAL)
    small_label(slide, 7.22, 2.39, "seed 0  /  loss", PINK)
    text(slide, 1.02, 2.89, 2.08, 1.04, "1st", 47, NAVY, True, FONT_DISPLAY)
    text(slide, 7.22, 2.89, 2.08, 1.04, "3rd", 47, NAVY, True, FONT_DISPLAY)
    text(slide, 3.35, 3.23, 2.54, 0.30, "of 3 karts", 16, MUTED)
    text(slide, 9.54, 3.23, 2.54, 0.30, "of 3 karts", 16, MUTED)
    line(slide, 1.02, 4.10, 6.05, 4.10, "C5DAD9", 1)
    line(slide, 7.22, 4.10, 12.25, 4.10, "E5D3DA", 1)
    text(slide, 1.03, 4.39, 4.92, 0.31, "1,001 steps   ·   reward 501.84", 17, INK, True)
    text(slide, 7.22, 4.39, 4.92, 0.31, "1,029 steps   ·   reward 191.36", 17, INK, True)
    text(slide, 1.03, 5.04, 5.00, 0.24, "Tux reached the finish ahead of both rivals.", 12, MUTED)
    text(slide, 7.22, 5.04, 5.00, 0.24, "Tux finished the lap behind both rivals.", 12, MUTED)
    rect(slide, 0.68, 5.89, 11.97, 0.74, NAVY, rounded=True)
    text(slide, 0.96, 6.08, 11.43, 0.35,
         "Takeaway  ·  Both races finished; only one won. These seeds are examples, not a win-rate estimate.",
         14, WHITE)
    return slide


def main():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    for builder in (slide1, slide2, slide3, slide4, slide5,
                    slide6, slide7, slide8, slide9):
        builder(prs)
    prs.core_properties.title = "Learning to race in SuperTuxKart"
    prs.core_properties.subject = "PPO kart racing project presentation"
    prs.core_properties.keywords = "SuperTuxKart, PPO, reinforcement learning"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
