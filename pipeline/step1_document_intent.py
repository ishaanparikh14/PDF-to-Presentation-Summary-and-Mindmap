import fitz  # PyMuPDF
import re
import json
import sys
from pathlib import Path

# =====================================================
# ABSOLUTE PATH SETUP (THIS FIXES YOUR ERROR)
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Allow PDF path to be passed as command line argument
if len(sys.argv) > 1:
    PDF_PATH = Path(sys.argv[1])
else:
    PDF_PATH = BASE_DIR / "data" / "input" / "sample.pdf"

OUTPUT_DIR = BASE_DIR / "data" / "extracted"
IMAGE_DIR = OUTPUT_DIR / "images"

RAW_TEXT_FILE = OUTPUT_DIR / "extracted_raw.json"
STRUCTURED_FILE = OUTPUT_DIR / "structured_doc.json"
INTENT_FILE = OUTPUT_DIR / "document_intent.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# ---- Hard stop if PDF not found (clear error) ----
if not PDF_PATH.exists():
    raise FileNotFoundError(f"PDF NOT FOUND AT: {PDF_PATH}")

# =====================================================
# HELPERS
# =====================================================

def looks_like_heading(text, font_size, avg_font):
    text = text.strip()

    # Rule 1: Numbered headings (1., 2.1, etc.)
    if re.match(r"^\d+(\.\d+)*\.\s+", text):
        return True

    # Rule 2: Short, emphasized headings
    if font_size >= avg_font * 1.15 and len(text) <= 60:
        return True

    return False


def is_equation(text):
    return bool(re.search(r"[=∫Σ∂λμπ^_]", text))

# =====================================================
# PDF EXTRACTION (TEXT + IMAGES)
# =====================================================

def extract_pdf(pdf_path):
    doc = fitz.open(str(pdf_path))
    pages = []

    for page_index, page in enumerate(doc):
        blocks = page.get_text("dict")["blocks"]
        page_items = []

        for block in blocks:
            # ---------- TEXT ----------
            if "lines" in block:
                for line in block["lines"]:
                    text = " ".join(span["text"] for span in line["spans"]).strip()
                    if not text:
                        continue

                    font_size = max(span["size"] for span in line["spans"])
                    page_items.append({
                        "type": "text",
                        "text": text,
                        "font_size": font_size
                    })

            # ---------- IMAGE ----------
            if block.get("type") == 1 and "image" in block:
                image_bytes = block["image"]
                image_name = f"page_{page_index+1}_img_{block['number']}.png"
                image_path = IMAGE_DIR / image_name

                with open(image_path, "wb") as f:
                    f.write(image_bytes)

                page_items.append({
                    "type": "image",
                    "file": str(image_path),
                    "bbox": block["bbox"]
                })

        pages.append({
            "page": page_index + 1,
            "items": page_items
        })

    return pages

# =====================================================
# SECTION BUILDING
# =====================================================

def build_sections(pages):
    sections = []
    current_section = None

    # Compute average font size
    font_sizes = [
        item["font_size"]
        for page in pages
        for item in page["items"]
        if item["type"] == "text"
    ]
    avg_font = sum(font_sizes) / max(len(font_sizes), 1)

    for page in pages:
        for item in page["items"]:
            if item["type"] == "text":
                is_heading = looks_like_heading(
                    item["text"],
                    item["font_size"],
                    avg_font
                )

                if is_heading:
                    if current_section and current_section["content_units"]:
                        sections.append(current_section)

                    current_section = {
                        "title": item["text"],
                        "content_units": []
                    }
                else:
                    if current_section:
                        current_section["content_units"].append(item)

            elif item["type"] == "image":
                if current_section:
                    current_section["content_units"].append(item)

    # Append last valid section
    if current_section and current_section["content_units"]:
        sections.append(current_section)

    return sections


# =====================================================
# PEDAGOGICAL ENRICHMENT
# =====================================================

def enrich_sections(sections):
    for sec in sections:
        enriched = []
        buffer = []

        def flush_buffer():
            if buffer:
                enriched.append({
                    "unit_type": "narrative",
                    "content": " ".join(buffer),
                    "ppt": {
                        "include": True,
                        "text_density": "low"
                    },
                    "video": {
                        "visualization": "text_fade_in"
                    }
                })
                buffer.clear()

        for unit in sec["content_units"]:
            if unit["type"] == "text":
                if is_equation(unit["text"]):
                    flush_buffer()
                    enriched.append({
                        "unit_type": "equation",
                        "content": unit["text"],
                        "ppt": {
                            "include": True,
                            "style": "large_equation"
                        },
                        "video": {
                            "visualization": "stepwise_equation_reveal",
                            "pause_after_seconds": 1.2
                        }
                    })
                else:
                    buffer.append(unit["text"])

            elif unit["type"] == "image":
                flush_buffer()
                enriched.append({
                    "unit_type": "figure",
                    "image_file": unit["file"],
                    "bbox": unit["bbox"],
                    "ppt": {
                        "include": True,
                        "layout": "image_dominant"
                    },
                    "video": {
                        "display_original": True,
                        "camera_motion": "slow_zoom"
                    }
                })

        flush_buffer()
        sec["content_units"] = enriched

    return sections

# =====================================================
# DOCUMENT-LEVEL INTENT
# =====================================================

def generate_document_intent(sections):
    equation_count = sum(
        1 for s in sections for u in s["content_units"]
        if u["unit_type"] == "equation"
    )

    if equation_count > 3:
        doc_type = "math-heavy"
    elif equation_count == 0:
        doc_type = "theory-heavy"
    else:
        doc_type = "mixed"

    return {
        "document_metadata": {
            "title": sections[0]["title"] if sections else "Untitled",
            "audience_level": "undergraduate",
            "estimated_video_minutes": min(15, 2 + len(sections) * 2)
        },
        "coverage_policy": {
            "drop_content": False,
            "equations_must_be_shown": True,
            "figures_must_be_shown": True
        },
        "pedagogical_strategy": {
            "flow": "context → intuition → formalism → example",
            "math_handling": "visualized_stepwise",
            "figure_handling": "explain_then_annotate"
        },
        "document_type": doc_type,
        "sections": sections
    }

# =====================================================
# MAIN
# =====================================================

def main():
    pages = extract_pdf(PDF_PATH)
    json.dump(pages, open(RAW_TEXT_FILE, "w", encoding="utf-8"), indent=2)

    sections = build_sections(pages)
    # If no sections detected, fallback to a single default section containing all items
    if not sections:
        all_items = []
        for page in pages:
            all_items.extend(page["items"])
        sections = [{"title": "Document", "content_units": all_items}]
    sections = enrich_sections(sections)
    json.dump(sections, open(STRUCTURED_FILE, "w", encoding="utf-8"), indent=2)

    intent = generate_document_intent(sections)
    json.dump(intent, open(INTENT_FILE, "w", encoding="utf-8"), indent=2)

    print("STEP 1 COMPLETE — Maximum-detail document_intent.json generated successfully.")

if __name__ == "__main__":
    main()
