"""
Generate high-quality mind map using Groq AI.

This script:
1. Extracts document content from scenes.json
2. Sends to Groq with structured prompt for mind map generation
3. Parses and saves the resulting conceptual hierarchy
4. Renders beautiful PNG visualization
"""

import json
import os
from pathlib import Path
from groq import Groq

ROOT_DIR = Path(__file__).resolve().parent.parent
SCENE_GRAPH_PATH = ROOT_DIR / "data" / "scene_graph" / "scenes.json"
SUMMARY_DIR = ROOT_DIR / "insights" / "summary"
MINDMAP_DIR = ROOT_DIR / "insights" / "mindmap"

SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
MINDMAP_DIR.mkdir(parents=True, exist_ok=True)


def load_document_content():
    """Extract full document text from scene graph."""
    with open(SCENE_GRAPH_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    scenes = data.get("scenes", [])
    sections = {}
    
    for scene in scenes:
        section = scene.get("section", "Section")
        content = scene.get("content", {})
        text = content.get("text", "")
        equation = content.get("equation", "")
        
        if section not in sections:
            sections[section] = []
        
        if text:
            sections[section].append(text)
        if equation:
            sections[section].append(f"[Equation: {equation}]")
    
    # Build full document text
    doc_text = ""
    for section, texts in sections.items():
        doc_text += f"\n\n# {section}\n"
        doc_text += " ".join(texts)
    
    return doc_text.strip()


def generate_mindmap_with_groq(document_text):
    """Use Groq to generate a structured mind map."""
    
    # Configure Groq API
    api_key = os.getenv("GROQ_API_KEY", "YOUR API KEY")
    
    client = Groq(api_key=api_key)
    
    prompt = f"""You are an expert knowledge architect designing a visually clear, infographic-style mind map.

DESIGN PHILOSOPHY:
Think like a professional infographic: clean, focused, visually engaging, NO clutter.

STRUCTURAL RULES:
1. Root: 1-2 word essence (e.g., "AI", "Learning", "Systems")
2. Top-level branches: 5-7 major themes, each representing a distinct ROLE or FUNCTION
3. Branch naming: Action-oriented (e.g., "Understanding", "Building", "Optimizing", "Validating") - NOT listing
4. Sub-concepts: 2-3 per branch, each 2-4 words, visually distinct and memorable
5. Depth: EXACTLY 2 levels (root → branch → sub-concept), no deeper
6. Zero duplication or concept overlap

VISUAL CLARITY FIRST:
- Each branch must be thematically coherent and visually distinct
- Sub-concepts should be immediately understandable (avoid jargon)
- Prefer concrete nouns and action verbs
- Remove obvious, low-information nodes
- Prioritize HIGH-IMPACT ideas only

Document to analyze:
{document_text}

Generate ONLY this JSON:
{{
  "root": "One or Two Word Theme",
  "children": [
    {{
      "topic": "Role/Function Name",
      "children": [
        {{"topic": "Concept 1"}},
        {{"topic": "Concept 2"}},
        {{"topic": "Concept 3"}}
      ]
    }},
    ... continue for 5-7 branches total ...
  ]
}}

EXCELLENT BRANCH NAMES (Role-Based):
✓ "Understanding" (theory, concepts, definitions)
✓ "Building" (design, architecture, components)
✓ "Optimizing" (performance, tuning, efficiency)
✓ "Validating" (testing, verification, evaluation)
✓ "Deploying" (implementation, serving, monitoring)
✓ "Addressing" (challenges, risks, limitations)
✓ "Advancing" (future, innovations, trends)

Output ONLY valid JSON, no markdown, no explanations."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert academic researcher who creates structured mind maps. You always output valid JSON only."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=4000
    )
    
    # Extract JSON from response
    text = response.choices[0].message.content.strip()
    
    # Remove markdown code blocks if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    
    mindmap = json.loads(text)
    return mindmap


def generate_summary_with_groq(document_text):
    """Use Groq to generate hierarchical summary."""
    
    api_key = os.getenv("GROQ_API_KEY", "YOUR API KEY")
    
    client = Groq(api_key=api_key)
    
    prompt = f"""You are an expert academic researcher creating lecture notes.

Generate a hierarchical summary with:
- Clear section headings (use ##)
- Bullet points ONLY (no paragraphs)
- Each bullet conveys ONE distinct idea
- Answer: What is it? Why it matters? How it works?
- NO repetition
- Preserve important equations
- Tone: IIT lecture notes style

Document:
{document_text}

Output format:
## Section Name
- Key point explaining core concept
- Another distinct insight
  Equation: [if applicable]

Generate the summary now."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert academic researcher who creates clear, structured summaries in lecture note format."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=4000
    )
    
    return response.choices[0].message.content.strip()


def save_outputs(mindmap, summary):
    """Save mind map and summary to files."""
    # Save mindmap JSON
    with open(MINDMAP_DIR / "mindmap.json", "w", encoding="utf-8") as f:
        json.dump(mindmap, f, indent=2, ensure_ascii=False)
    
    # Save mindmap as Mermaid
    mermaid = ["```mermaid", "mindmap", f"  {mindmap['root']}"]
    
    def add_children(children, depth):
        for child in children:
            indent = "  " * (depth + 1)
            mermaid.append(f"{indent}{child['topic']}")
            if "children" in child:
                add_children(child["children"], depth + 1)
    
    add_children(mindmap.get("children", []), 1)
    mermaid.append("```")
    
    with open(MINDMAP_DIR / "mindmap.md", "w", encoding="utf-8") as f:
        f.write("\n".join(mermaid))
    
    # Save summary
    with open(SUMMARY_DIR / "summary.txt", "w", encoding="utf-8") as f:
        f.write(summary)


def main():
    print("Loading document...")
    doc_text = load_document_content()
    
    print("Generating mind map with Groq AI...")
    mindmap = generate_mindmap_with_groq(doc_text)
    
    print("Generating summary with Groq AI...")
    summary = generate_summary_with_groq(doc_text)
    
    print("Saving outputs...")
    save_outputs(mindmap, summary)
    
    print("\nGeneration complete!")
    print(f"  Mind map: {MINDMAP_DIR / 'mindmap.json'}")
    print(f"  Summary: {SUMMARY_DIR / 'summary.txt'}")
    
    # Render PNG
    print("\nRendering mind map PNG...")
    import subprocess
    subprocess.run(["python", str(MINDMAP_DIR / "render_mindmap.py")])


if __name__ == "__main__":
    main()
