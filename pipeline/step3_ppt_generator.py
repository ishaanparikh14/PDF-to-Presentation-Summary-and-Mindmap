from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pathlib import Path
import json
import random

BASE_DIR = Path(__file__).resolve().parent.parent
SCENE_FILE = BASE_DIR / "data" / "scene_graph" / "scenes.json"
PPT_OUT = BASE_DIR / "ppt" / "generated" / "presentation.pptx"
PPT_OUT.parent.mkdir(parents=True, exist_ok=True)

# ---------- Visual assets (fallback images) ----------
ASSET_DIR = BASE_DIR / "assets"
ASSET_DIR.mkdir(exist_ok=True)

# Add 2–3 abstract PNGs here manually if you want (optional)
PLACEHOLDER_IMAGES = [
    ASSET_DIR / "abstract1.png",
    ASSET_DIR / "abstract2.png",
    ASSET_DIR / "abstract3.png",
]

# ---------- Theme ----------
BG = RGBColor(15, 23, 42)
TEXT = RGBColor(248, 250, 252)
ACCENT = RGBColor(56, 189, 248)

def set_bg(slide):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG

def title_slide(prs, title):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)

    box = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(8), Inches(1.5))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = TEXT
    p.alignment = PP_ALIGN.CENTER

def narrative_slide(prs, title, text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)

    # Title
    tbox = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(8), Inches(0.8))
    t = tbox.text_frame.paragraphs[0]
    t.text = title
    t.font.size = Pt(28)
    t.font.bold = True
    t.font.color.rgb = TEXT

    # Text column
    text_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(4.5), Inches(4))
    tf = text_box.text_frame
    tf.clear()

    for line in text.split(". "):
        p = tf.add_paragraph() if tf.text else tf.paragraphs[0]
        p.text = "• " + line.strip()
        p.font.size = Pt(18)
        p.font.color.rgb = TEXT

    # Visual panel (right side)
    if any(img.exists() for img in PLACEHOLDER_IMAGES):
        img = random.choice([i for i in PLACEHOLDER_IMAGES if i.exists()])
        slide.shapes.add_picture(img, Inches(5.6), Inches(1.8), Inches(3.5))
    else:
        panel = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
            Inches(5.6), Inches(1.8), Inches(3.5), Inches(3)
        )
        panel.fill.solid()
        panel.fill.fore_color.rgb = ACCENT
        panel.line.fill.background()

def equation_slide(prs, title, equation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)

    # Title
    tbox = slide.shapes.add_textbox(Inches(1), Inches(0.6), Inches(8), Inches(0.8))
    t = tbox.text_frame.paragraphs[0]
    t.text = title
    t.font.size = Pt(26)
    t.font.bold = True
    t.font.color.rgb = TEXT

    # Equation card
    card = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(1.5), Inches(2.2), Inches(7), Inches(2.2)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = ACCENT
    card.line.fill.background()

    eq_box = slide.shapes.add_textbox(Inches(2), Inches(2.8), Inches(6), Inches(1.2))
    p = eq_box.text_frame.paragraphs[0]
    p.text = equation
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = RGBColor(15, 23, 42)
    p.alignment = PP_ALIGN.CENTER

def main():
    with open(SCENE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    prs = Presentation()
    title_slide(prs, data["document_title"])

    for scene in data["scenes"]:
        if scene["unit_type"] == "narrative":
            narrative_slide(prs, scene["section"], scene["content"]["text"])
        elif scene["unit_type"] == "equation":
            equation_slide(prs, scene["section"], scene["content"]["equation"])

    prs.save(PPT_OUT)
    print("STEP 3 COMPLETE: Neat, image-aware PPT generated.")

if __name__ == "__main__":
    main()
