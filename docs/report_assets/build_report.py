"""Build the concise Word report from the current race implementation."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent
OUTPUT = ROOT / "docs" / "SuperTuxKart_RL_Project_Report.docx"
NAVY = (19, 34, 55)
BLUE = (36, 103, 158)
CYAN = (29, 160, 185)
GOLD = (226, 173, 42)
PINK = (219, 98, 143)
PALE = (240, 246, 250)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def draw_box(draw, rect, title, detail, fill, title_size=31):
    draw.rounded_rectangle(rect, radius=20, fill=fill)
    x0, y0, x1, y1 = rect
    title_font = ImageFont.truetype(BOLD, title_size)
    detail_font = ImageFont.truetype(FONT, 22)
    title_width = draw.textbbox((0, 0), title, font=title_font)[2]
    detail_width = draw.textbbox((0, 0), detail, font=detail_font)[2]
    draw.text(((x0 + x1 - title_width) / 2, y0 + 28), title,
              font=title_font, fill="white")
    draw.text(((x0 + x1 - detail_width) / 2, y0 + 79), detail,
              font=detail_font, fill="white")


def arrow(draw, start, end, color=CYAN, width=9):
    draw.line((start, end), fill=color, width=width)
    ex, ey = end
    sx, sy = start
    if ex > sx:
        head = [(ex, ey), (ex - 22, ey - 14), (ex - 22, ey + 14)]
    elif ex < sx:
        head = [(ex, ey), (ex + 22, ey - 14), (ex + 22, ey + 14)]
    elif ey > sy:
        head = [(ex, ey), (ex - 14, ey - 22), (ex + 14, ey - 22)]
    else:
        head = [(ex, ey), (ex - 14, ey + 22), (ex + 14, ey + 22)]
    draw.polygon(head, fill=color)


def make_figures():
    scene = Image.open(ROOT / "images" / "abyss_image.png").convert("RGB")
    scene.crop((0, 170, scene.width, 760)).save(ASSETS / "abyss_scene.png")

    image = Image.new("RGB", (1600, 390), PALE)
    d = ImageDraw.Draw(image)
    boxes = [
        ((34, 42, 332, 174), "Game world", "Abyss + AI karts", NAVY),
        ((438, 42, 736, 174), "Observation", "46 numeric values", BLUE),
        ((842, 42, 1140, 174), "PPO policy", "MlpPolicy", NAVY),
        ((1246, 42, 1544, 174), "Action", "throttle + steer", BLUE),
    ]
    for rect, title, detail, fill in boxes:
        draw_box(d, rect, title, detail, fill)
    for x in (332, 736, 1140):
        arrow(d, (x + 8, 108), (x + 96, 108))
    d.line([(1395, 180), (1395, 296), (186, 296), (186, 180)],
           fill=CYAN, width=8, joint="curve")
    arrow(d, (186, 220), (186, 179))
    reward_font = ImageFont.truetype(BOLD, 25)
    message = "Reward + next state after each step"
    d.rounded_rectangle((485, 250, 1115, 347), radius=18, fill=(220, 233, 242))
    message_width = d.textbbox((0, 0), message, font=reward_font)[2]
    d.text(((1600 - message_width) / 2, 281), message,
           font=reward_font, fill=NAVY)
    image.save(ASSETS / "interaction_flow.png")

    image = Image.new("RGB", (1600, 330), PALE)
    d = ImageDraw.Draw(image)
    stages = [
        ((32, 67, 324, 215), "Collect", "2,048 race steps", NAVY),
        ((434, 67, 726, 215), "Estimate", "returns + advantage", BLUE),
        ((836, 67, 1128, 215), "Optimize", "clipped PPO objective", NAVY),
        ((1238, 67, 1530, 215), "Repeat", "updated controller", BLUE),
    ]
    for rect, title, detail, fill in stages:
        draw_box(d, rect, title, detail, fill)
    for x in (324, 726, 1128):
        arrow(d, (x + 7, 141), (x + 100, 141))
    d.text((33, 267), "The same rollout is reused for 10 PPO optimization epochs.",
           font=ImageFont.truetype(FONT, 26), fill=NAVY)
    image.save(ASSETS / "ppo_flow.png")


def set_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        set_shading(cell, "19314F")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(values):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index % 2 == 0:
                set_shading(cells[i], "F0F6FA")
    if widths:
        for row in table.rows:
            for cell, width in zip(row.cells, widths):
                cell.width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def paragraph(doc, text="", style=None):
    p = doc.add_paragraph(style=style)
    p.add_run(text)
    p.paragraph_format.space_after = Pt(5)
    return p


def picture(doc, path, width, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(path), width=Inches(width))
    c = doc.add_paragraph(caption, style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(7)


def title(doc, label):
    p = doc.add_paragraph(style="Title")
    p.add_run(label)
    p.paragraph_format.space_after = Pt(4)


def heading(doc, text):
    p = doc.add_paragraph(text, style="Heading 1")
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(5)


def bullet(doc, label, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(label + " ").bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(3)


def page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    paragraph.add_run("SuperTuxKart RL  •  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def make_document():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.72)
    section.right_margin = Inches(0.72)
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)
    page_number(section.footer.paragraphs[0])

    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor(*NAVY)
    normal.paragraph_format.space_after = Pt(4)
    for name, size in (("Title", 23), ("Heading 1", 14)):
        style = doc.styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(*NAVY)
    doc.styles["Caption"].font.size = Pt(8)
    doc.styles["Caption"].font.italic = True

    title(doc, "Learning to race in SuperTuxKart")
    paragraph(doc, "A concise project report  |  PPO controller  |  three-kart USA Race")
    heading(doc, "1  The game and its objective")
    paragraph(doc, "SuperTuxKart is a kart racing game. Here, a red Tux kart is controlled by an RL agent on the underwater Abyss track. The dashboard calls this event “USA Race.” The goal is to finish one lap ahead of two AI opponents, Nolok and Sara.")
    picture(doc, ASSETS / "abyss_scene.png", 6.82,
            "Figure 1. The underwater course: curved road, pickups and a banana obstacle.")
    bullet(doc, "Track control.", "The kart must follow bends and stay near the road center while moving forward.")
    bullet(doc, "Static hazards.", "Bananas and track boundaries can disrupt progress; avoiding them is useful but is not given a separate reward term.")
    bullet(doc, "Opponents.", "Two AI karts share the track and can overtake the agent. The default setting uses easy AI (difficulty 0).")

    doc.add_page_break()
    heading(doc, "2  Game–agent framework")
    paragraph(doc, "At each simulation step, the environment returns a 46-value numeric observation. PPO selects acceleration and steering; the game advances all three karts, then returns a reward and the next observation. The camera, map and labels help the viewer but are not fed to the policy.")
    picture(doc, ASSETS / "interaction_flow.png", 6.82,
            "Figure 2. Closed-loop interaction between the race and the controller.")
    heading(doc, "3  The RL model: Proximal Policy Optimization")
    paragraph(doc, "A multilayer perceptron (MlpPolicy) maps state s to a continuous action a. PPO improves that policy after collecting a rollout while limiting how far each update moves from the old policy.")
    picture(doc, ASSETS / "ppo_flow.png", 6.82,
            "Figure 3. One PPO training cycle in the current training script.")
    p = paragraph(doc)
    p.add_run("Policy update: ").bold = True
    p.add_run("maximize E[min(rₜAₜ, clip(rₜ, 1−ε, 1+ε)Aₜ)], where rₜ = πnew(aₜ|sₜ)/πold(aₜ|sₜ).")
    p = paragraph(doc)
    p.add_run("Pseudocode").bold = True
    for line in (
        "initialize policy and race",
        "repeat: collect 2,048 (state, action, reward, next state) steps",
        "        estimate returns and advantages",
        "        update policy for 10 epochs using clipped PPO",
        "until the requested training steps are reached",
    ):
        q = doc.add_paragraph(line)
        q.style = "No Spacing"
        for run in q.runs:
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)

    doc.add_page_break()
    heading(doc, "4  States, actions and reward")
    paragraph(doc, "The observation wrapper flattens eight selected feature groups into 46 numbers. Coordinates are expressed relative to the kart where applicable.")
    add_table(doc, ["State group", "What it tells the controller"], [
        ("velocity; max_steer_angle", "Current motion and steering capability"),
        ("center_path_distance; center_path", "Lateral offset and direction to the path center"),
        ("front", "Kart forward direction"),
        ("paths_start; paths_end; paths_width", "Shape and width of the upcoming route"),
    ], [2.42, 4.40])
    paragraph(doc, "The action is a two-value continuous vector: acceleration in [0, 1] and steering in [−1, 1]. Braking, nitro, drifting and firing are outside this controller’s action space.")
    p = paragraph(doc)
    p.add_run("Reward per step: ").bold = True
    p.add_run("rₜ = (dₜ − dₜ₋₁)/10 + (1 − pₜ/3)(3 + 7fₜ) − 0.1 + 10fₜ")
    paragraph(doc, "Here d is progress along the course, p is race position (1 is first), and f is 1 only when Tux finishes. The terms encourage forward progress, better rank and finishing; −0.1 is a step cost.")
    paragraph(doc, "Important limitation: item locations and other-kart positions exist in the game state but are not included in the 46-value policy observation. The model has no direct obstacle or opponent coordinates.")
    heading(doc, "5  Training phase")
    paragraph(doc, "The current train.py starts a new PPO MlpPolicy and learns from repeated races. Defaults: 250,000 steps, 2,048 steps per rollout, 64-sample minibatches, learning rate 2.5×10⁻⁴, discount γ=0.99 and GAE λ=0.95. The game runs with three karts and a 1,500-step episode limit.")
    paragraph(doc, "A training callback shows the RL camera and prints live reward, rank, speed, steering and distance to finish every 100 steps or 10 seconds. After each rollout, PPO updates its weights and eventually saves models/my_model.zip. --headless skips the dashboard for faster training.")
    paragraph(doc, "The bundled pretrained checkpoint used below is loaded separately for testing; this report does not assume it was produced by the current train.py run.")

    doc.add_page_break()
    heading(doc, "6  Test phase")
    paragraph(doc, "test_pretrained_ppo.py loads models/ppo_supertuxkart.zip and runs deterministic predictions without updating weights. It uses the same observation and action wrappers, three-kart race, easy AI by default, and an RL-centered camera. A seed makes the race repeatable.")
    picture(doc, ASSETS / "race_dashboard.png", 6.82,
            "Figure 4. Current live view: Tux’s camera, track map, rank and telemetry.")
    heading(doc, "7  Two observed outcomes")
    paragraph(doc, "Using the bundled pretrained checkpoint, easy AI, deterministic actions and one lap:")
    add_table(doc, ["Outcome", "Seed", "RL final rank", "Steps", "Total reward"], [
        ("Win", "1", "1 / 3", "1,001", "501.84"),
        ("Loss", "0", "3 / 3", "1,029", "191.36"),
    ], [1.2, 0.8, 1.5, 1.0, 2.32])
    paragraph(doc, "Both races reached the finish. The loss means the RL kart finished behind both opponents, not that it failed to complete the lap. These are examples, not an estimated win rate.")
    paragraph(doc, "Implementation reference: train.py, test_pretrained_ppo.py, stk_actor/race_setup.py, stk_actor/wrappers.py and the installed pystk2_gymnasium environment reward function.")

    doc.core_properties.title = "Learning to race in SuperTuxKart"
    doc.core_properties.subject = "Concise PPO game development report"
    doc.core_properties.keywords = "SuperTuxKart, reinforcement learning, PPO"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    make_figures()
    make_document()
