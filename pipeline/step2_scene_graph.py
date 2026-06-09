import json
from pathlib import Path
import random

# =====================================================
# PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INTENT_FILE = BASE_DIR / "data" / "extracted" / "document_intent.json"
SCENE_DIR = BASE_DIR / "data" / "scene_graph"
SCENE_FILE = SCENE_DIR / "scenes.json"

SCENE_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# CONFIG — allows PPT style variation
# =====================================================

PPT_LAYOUT_STYLES = [
    "minimal_centered",
    "image_left_text_right",
    "text_left_image_right",
    "full_bleed_visual",
    "equation_focus"
]

CAMERA_STYLES = [
    "static",
    "slow_zoom",
    "pan_left",
    "pan_right"
]

# =====================================================
# SCENE GENERATION
# =====================================================

def generate_scene(section_title, unit, scene_id):
    scene = {
        "scene_id": scene_id,
        "section": section_title,
        "unit_type": unit["unit_type"],
        "ppt_layout": random.choice(PPT_LAYOUT_STYLES),
        "camera_motion": random.choice(CAMERA_STYLES),
        "duration_seconds": 6,
        "content": {}
    }

    if unit["unit_type"] == "narrative":
        scene["content"] = {
            "text": unit["content"],
            "narration": unit["content"]
        }
        scene["duration_seconds"] = 5

    elif unit["unit_type"] == "equation":
        scene["content"] = {
            "equation": unit["content"],
            "narration": "Let us carefully understand this equation step by step."
        }
        scene["ppt_layout"] = "equation_focus"
        scene["duration_seconds"] = 8

    elif unit["unit_type"] == "figure":
        scene["content"] = {
            "image": unit["image_file"],
            "narration": "Let us examine this figure carefully."
        }
        scene["duration_seconds"] = 7

    return scene

# =====================================================
# MAIN
# =====================================================

def main():
    with open(INTENT_FILE, "r", encoding="utf-8") as f:
        intent = json.load(f)

    scenes = []
    scene_id = 1

    for section in intent["sections"]:
        for unit in section["content_units"]:
            scene = generate_scene(section["title"], unit, scene_id)
            scenes.append(scene)
            scene_id += 1

    output = {
        "document_title": intent["document_metadata"]["title"],
        "total_scenes": len(scenes),
        "scenes": scenes
    }

    with open(SCENE_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"STEP 2 COMPLETE: {len(scenes)} scenes generated.")

if __name__ == "__main__":
    main()
