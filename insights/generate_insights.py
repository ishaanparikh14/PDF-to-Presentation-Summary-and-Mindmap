"""Academic-grade insight generation: hierarchical summary and true mind map.

Philosophy:
- Think like a professor preparing lecture notes
- Organize by IDEAS, not by paragraphs or keywords
- One appearance per concept (NO OVERLAP)
- Depth over breadth

Outputs:
- insights/summary/summary.txt (hierarchical academic bullets)
- insights/mindmap/mindmap.json (true conceptual hierarchy)
- insights/mindmap/mindmap.md (mermaid visualization)
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict

ROOT_DIR = Path(__file__).resolve().parent.parent
SCENE_GRAPH_PATH = ROOT_DIR / "data" / "scene_graph" / "scenes.json"
SUMMARY_DIR = ROOT_DIR / "insights" / "summary"
MINDMAP_DIR = ROOT_DIR / "insights" / "mindmap"

SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
MINDMAP_DIR.mkdir(parents=True, exist_ok=True)


class AcademicInsightGenerator:
    """Generate academic-quality summaries and mind maps from document structure."""

    def __init__(self):
        self.scenes = []
        self.sections = {}  # section_name -> list of content
        self.concepts = {}  # concept_id -> {name, definition, related, level}
        self.equations = []

    def load_document(self, path: Path) -> None:
        """Load and parse scene graph."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.scenes = data.get("scenes", [])

    def extract_conceptual_structure(self) -> None:
        """Extract sections, concepts, and relationships from scenes."""
        current_section = None

        for scene in self.scenes:
            section_name = scene.get("section", "Untitled")
            content = scene.get("content", {})
            text = content.get("text", "")
            equation = content.get("equation", "")

            if section_name not in self.sections:
                self.sections[section_name] = []
                current_section = section_name

            self.sections[section_name].append({
                "text": text,
                "equation": equation,
                "type": scene.get("unit_type", "narrative")
            })

            if equation:
                self.equations.append({"section": section_name, "eq": equation})

    def extract_key_concepts(self, text: str, section: str) -> List[Tuple[str, str]]:
        """Extract key concept-definition pairs from text.

        Returns list of (concept, brief_definition)
        """
        concepts = []

        # Pattern: "X is a Y" or "X refers to Y"
        patterns = [
            r"(\w+[\w\s]*?)\s+(?:is|are|refers to|denotes|represents|means|called)\s+([^.]+\.)(?:\s|$)",
            r"(\w+[\w\s]*?)\s+(?:involves|comprises|consists of)\s+([^.]+\.)(?:\s|$)",
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                concept = match.group(1).strip()
                definition = match.group(2).strip()
                if len(concept) > 3 and len(concept) < 80:
                    concepts.append((concept, definition))

        return concepts[:3]  # Top 3 per section

    def organize_ideas_hierarchically(self) -> Dict:
        """Organize extracted concepts into action-oriented mindmap structure.
        
        Creates a clean mindmap with 7 action-oriented branches:
        - Understanding, Building, Optimizing, Validating, Deploying, Advancing, Addressing
        Each branch has 3 sub-concepts.
        """
        # Get document title
        doc_title = self._extract_document_title()
        
        # Categorize all content into action-oriented branches
        branch_content = self._categorize_into_branches()
        
        # Extract sub-concepts for each branch
        branch_concepts = {}
        for branch_name, sections in branch_content.items():
            branch_concepts[branch_name] = self._extract_branch_subconcepts(branch_name, sections)
        
        # Build the mindmap structure
        return self._build_action_mindmap(doc_title, branch_concepts)

    def _extract_document_title(self) -> str:
        """Extract meaningful document title."""
        if not self.scenes:
            return "Document"
        
        # Try to get from first section
        first_scene = self.scenes[0]
        section = first_scene.get("section", "")
        
        if section:
            # Extract first 2-3 meaningful words
            words = section.split()
            meaningful = [w for w in words[:3] if len(w) > 2 and w.lower() not in ['the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'for']]
            if meaningful:
                return " ".join(meaningful[:2])
        
        # Fallback: look for common document titles
        all_text = " ".join([s.get("section", "") for s in self.scenes[:5]])
        if "machine learning" in all_text.lower():
            return "Machine Learning"
        elif "neural" in all_text.lower():
            return "Neural Networks"
        elif "deep learning" in all_text.lower():
            return "Deep Learning"
        
        return "Document"

    def _categorize_into_branches(self) -> Dict[str, List[str]]:
        """Categorize sections into 7 action-oriented branches."""
        branches = {
            "Understanding": [],
            "Building": [],
            "Optimizing": [],
            "Validating": [],
            "Deploying": [],
            "Advancing": [],
            "Addressing": []
        }
        
        for section_name, contents in self.sections.items():
            section_lower = section_name.lower()
            section_text = " ".join([item.get("text", "").lower() for item in contents])
            combined = section_lower + " " + section_text
            
            # Understanding: foundations, theory, concepts, principles
            if any(term in combined for term in ["understand", "foundation", "theory", "concept", "principle", 
                                                  "basis", "introduction", "overview", "fundamental", "basics"]):
                branches["Understanding"].append(section_name)
            # Building: design, architecture, structure, components
            elif any(term in combined for term in ["build", "design", "architecture", "structure", "component", 
                                                    "create", "develop", "construct", "framework", "model"]):
                branches["Building"].append(section_name)
            # Optimizing: performance, efficiency, tuning, gradient
            elif any(term in combined for term in ["optimize", "improve", "efficiency", "performance", "tune", 
                                                    "enhance", "gradient", "optimization", "math", "equation"]):
                branches["Optimizing"].append(section_name)
            # Validating: testing, verification, evaluation, metrics
            elif any(term in combined for term in ["validate", "test", "verify", "evaluate", "metric", 
                                                    "assessment", "check", "measure", "accuracy"]):
                branches["Validating"].append(section_name)
            # Deploying: implementation, serving, production, monitoring
            elif any(term in combined for term in ["deploy", "implement", "serve", "production", "monitor", 
                                                    "application", "usage", "system", "service"]):
                branches["Deploying"].append(section_name)
            # Advancing: future, trends, innovation, emerging
            elif any(term in combined for term in ["advance", "future", "trend", "innovation", "emerging", 
                                                    "next", "evolution", "development", "research"]):
                branches["Advancing"].append(section_name)
            # Addressing: challenges, risks, limitations, problems
            elif any(term in combined for term in ["challenge", "risk", "limitation", "problem", "issue", 
                                                    "address", "overcome", "difficulty", "constraint"]):
                branches["Addressing"].append(section_name)
            # Default: assign to Understanding
            else:
                branches["Understanding"].append(section_name)
        
        return branches

    def _extract_branch_subconcepts(self, branch_name: str, sections: List[str]) -> List[str]:
        """Extract 3 clean sub-concepts for a branch."""
        # Template sub-concepts for each branch (used as fallback)
        templates = {
            "Understanding": ["Foundations", "Theory Basics", "Key Concepts"],
            "Building": ["Model Design", "Architecture", "Component Integration"],
            "Optimizing": ["Gradient Descent", "Efficiency Improvement", "Performance Tuning"],
            "Validating": ["Model Verification", "Evaluation Metrics", "Testing Methods"],
            "Deploying": ["Implementation Strategies", "Serving Models", "Monitoring Performance"],
            "Advancing": ["Future Trends", "Innovative Techniques", "Emerging Applications"],
            "Addressing": ["Common Challenges", "Risk Mitigation", "Limitation Analysis"]
        }
        
        # Extract concepts from actual content
        extracted = []
        all_text = ""
        
        for section in sections:
            content = self.sections.get(section, [])
            for item in content:
                text = item.get("text", "")
                if text:
                    all_text += " " + text
        
        # Extract key noun phrases (2-3 words, capitalized)
        # Pattern: Capitalized word + optional capitalized word + optional lowercase word
        noun_phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,1}(?:\s+[a-z]+){0,1}\b', all_text)
        
        # Filter and clean phrases
        seen = set()
        for phrase in noun_phrases:
            phrase = phrase.strip()
            words = phrase.split()
            
            # Skip common words and too short/long phrases
            if (len(phrase) >= 8 and len(phrase) <= 35 and 
                len(words) <= 3 and
                phrase.lower() not in ['the', 'this', 'that', 'these', 'those', 'with', 'from', 'into']):
                
                # Skip if it's just a single common word
                if len(words) == 1 and phrase.lower() in ['machine', 'learning', 'system', 'method', 'data', 'model']:
                    continue
                
                key = phrase.lower()
                if key not in seen:
                    seen.add(key)
                    extracted.append(phrase)
        
        # Extract action + noun patterns based on branch
        branch_patterns = {
            "Understanding": r'\b(?:Foundation|Theory|Concept|Principle|Basis|Fundamental|Basic)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            "Building": r'\b(?:Model|System|Architecture|Design|Framework|Component|Structure)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            "Optimizing": r'\b(?:Gradient|Performance|Efficiency|Optimization|Tuning|Improvement)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            "Validating": r'\b(?:Model|Evaluation|Testing|Verification|Metric|Assessment)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            "Deploying": r'\b(?:Implementation|Deployment|Serving|Monitoring|Production|Application)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            "Advancing": r'\b(?:Future|Trend|Innovation|Technique|Application|Development)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            "Addressing": r'\b(?:Challenge|Risk|Limitation|Problem|Issue|Constraint)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b'
        }
        
        pattern = branch_patterns.get(branch_name, r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b')
        matches = re.findall(pattern, all_text)
        for match in matches:
            match = match.strip()
            if 8 < len(match) < 40 and match.lower() not in seen:
                seen.add(match.lower())
                extracted.append(match)
        
        # Clean and prioritize extracted concepts
        cleaned = []
        for concept in extracted[:10]:
            words = concept.split()
            # Keep only 2-3 word concepts
            if 2 <= len(words) <= 3:
                cleaned.append(concept)
            elif len(words) > 3:
                # Take first 2-3 words
                cleaned.append(" ".join(words[:3]))
        
        # Remove duplicates while preserving order
        final = []
        seen_final = set()
        for c in cleaned:
            key = c.lower()
            if key not in seen_final:
                seen_final.add(key)
                final.append(c)
        
        # Use extracted concepts, fallback to templates
        if len(final) >= 3:
            return final[:3]
        elif len(final) > 0:
            # Mix extracted with templates
            result = final[:]
            template_list = templates.get(branch_name, [])
            for t in template_list:
                if len(result) >= 3:
                    break
                if t.lower() not in seen_final:
                    result.append(t)
                    seen_final.add(t.lower())
            return result[:3]
        else:
            # Use templates
            return templates.get(branch_name, ["Concept 1", "Concept 2", "Concept 3"])[:3]

    def _build_action_mindmap(self, root_title: str, branch_concepts: Dict[str, List[str]]) -> Dict:
        """Build the action-oriented mindmap structure."""
        root = {"root": root_title, "children": []}
        
        # Define branch order
        branch_order = ["Understanding", "Building", "Optimizing", "Validating", "Deploying", "Advancing", "Addressing"]
        
        for branch_name in branch_order:
            subconcepts = branch_concepts.get(branch_name, [])
            
            # Ensure we have exactly 3 sub-concepts
            while len(subconcepts) < 3:
                subconcepts.append(f"{branch_name} Concept {len(subconcepts) + 1}")
            
            branch_node = {
                "topic": branch_name,
                "children": []
            }
            
            # Add 3 sub-concepts
            for subconcept in subconcepts[:3]:
                branch_node["children"].append({
                    "topic": subconcept,
                    "children": []
                })
            
            root["children"].append(branch_node)
        
        return root

    def generate_hierarchical_summary(self) -> List[str]:
        """Generate academic-style hierarchical summary."""
        summary_lines: List[str] = []

        # Use the same branch categorization logic that drives the mindmap
        branch_content = self._categorize_into_branches()

        for branch_name, sections in branch_content.items():
            if not sections:
                continue

            summary_lines.append(f"## {branch_name}")
            summary_lines.append("")

            for section_name in sections:
                content = self.sections.get(section_name, [])
                if not content:
                    continue

                # Section heading
                summary_lines.append(f"- {section_name}:")

                for item in content:
                    text = item.get("text", "") or ""
                    sentences = [s.strip() for s in text.split(".") if s.strip()]
                    if sentences:
                        bullet = sentences[0].replace("•", "").strip()
                        if 15 <= len(bullet) <= 200:
                            summary_lines.append(f"  - {bullet}")

                    if item.get("equation"):
                        summary_lines.append(f"    - Equation: {item.get('equation')}")

                summary_lines.append("")

            summary_lines.append("")

        return summary_lines

    def save_summary(self, summary_lines: List[str]) -> None:
        """Save academic summary to file."""
        path = SUMMARY_DIR / "summary.txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(summary_lines))

    def save_mindmap_json(self, mindmap: Dict) -> None:
        """Save mind map as JSON."""
        path = MINDMAP_DIR / "mindmap.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(mindmap, f, indent=2, ensure_ascii=False)

    def save_mindmap_mermaid(self, mindmap: Dict) -> None:
        """Save mind map as Mermaid markdown."""
        path = MINDMAP_DIR / "mindmap.md"

        def build_mermaid(node: Dict, depth: int = 0) -> List[str]:
            lines = []
            if depth == 0:
                lines.append("```mermaid")
                lines.append("mindmap")
                lines.append(f"  {node.get('root', 'Document')}")
            for child in node.get("children", []):
                indent = "  " * (depth + 1)
                lines.append(f"{indent}{child.get('topic', 'Concept')}")
                for subchild in child.get("children", []):
                    sub_indent = "  " * (depth + 2)
                    lines.append(f"{sub_indent}{subchild.get('topic', 'Item')}")
                    for item in subchild.get("children", []):
                        item_indent = "  " * (depth + 3)
                        lines.append(f"{item_indent}{item.get('topic', 'Detail')}")
            if depth == 0:
                lines.append("```")
            return lines

        mermaid_text = "\n".join(build_mermaid(mindmap))
        with open(path, "w", encoding="utf-8") as f:
            f.write(mermaid_text)

    def generate(self) -> None:
        """Full pipeline: load → extract → organize → summarize → save."""
        self.load_document(SCENE_GRAPH_PATH)
        self.extract_conceptual_structure()
        
        # Generate summary
        summary = self.generate_hierarchical_summary()
        self.save_summary(summary)
        
        # Generate mind map
        mindmap = self.organize_ideas_hierarchically()
        self.save_mindmap_json(mindmap)
        self.save_mindmap_mermaid(mindmap)


def main():
    gen = AcademicInsightGenerator()
    gen.generate()
    print("Academic insights generated successfully")
    print(f"  Summary: {SUMMARY_DIR / 'summary.txt'}")
    print(f"  Mind map JSON: {MINDMAP_DIR / 'mindmap.json'}")
    print(f"  Mind map Mermaid: {MINDMAP_DIR / 'mindmap.md'}")


if __name__ == "__main__":
    main()
