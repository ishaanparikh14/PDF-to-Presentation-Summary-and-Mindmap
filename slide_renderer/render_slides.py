import json
import random
import re
import requests
import base64
from datetime import datetime
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import textwrap

# ---------- PATHS ----------
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
SCENE_FILE = PROJECT_ROOT / "data" / "scene_graph" / "scenes.json"
OUTPUT_FILE = BASE_DIR / "deck.html"
ASSETS_DIR = BASE_DIR / "assets"
ASSETS_DIR.mkdir(exist_ok=True)

# ---------- UNSPLASH API CREDENTIALS ----------
UNSPLASH_ACCESS_KEY = "bFCbh6mkYbXe77Y18TCdkrFtLq09-dpSNBJ9HS6XqH8"

# ---------- CSS / VISUAL STYLES ----------
STYLE = """
<style>
    :root {
        --bg-dark: #0f172a;
        --bg-card: #1e293b;
        --text-main: #f8fafc;
        --text-dull: #94a3b8;
        --accent-primary: #38bdf8;
        --accent-secondary: #818cf8;
        --accent-math: #f472b6;
        --accent-success: #34d399;
        
        --font-heading: 'Manrope', 'Inter', system-ui, sans-serif;
        --font-body: 'Manrope', 'Inter', system-ui, sans-serif;
        --font-mono: 'JetBrains Mono', 'Fira Code', monospace;
    }

    * { margin: 0; padding: 0; box-sizing: border-box; }

    body {
        background-color: var(--bg-dark);
        color: var(--text-main);
        font-family: var(--font-body);
        width: 100vw;
        height: 100vh;
        overflow-y: scroll;
        scroll-behavior: smooth;
        /* CRITICAL: REAL SLIDE BEHAVIOR */
        scroll-snap-type: y mandatory;
    }

    /* SLIDE CONTAINER */
    .slide {
        width: 100%;
        height: 100vh;
        scroll-snap-align: start;
        overflow: hidden;
        position: relative;
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 4vh 4vw;
        border-bottom: 2px solid #000;
    }

    /* DECORATIVE BACKGROUNDS */
    .slide::before {
        content: '';
        position: absolute;
        width: 60vw;
        height: 60vw;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.05) 0%, rgba(15, 23, 42, 0) 70%);
        top: -20%;
        right: -10%;
        border-radius: 50%;
        z-index: 0;
    }

    .container {
        max-width: 1400px;
        width: 100%;
        height: 100%;
        position: relative;
        z-index: 10;
        display: grid;
        /* Default layout: text left, visual right */
        grid-template-columns: 1.2fr 1fr; 
        gap: 4rem;
        align-items: center;
    }

    /* -- TYPOGRAPHY -- */
    h1 { font-family: var(--font-heading); font-size: 3.5rem; font-weight: 800; line-height: 1.1; margin-bottom: 1.5rem; color: var(--text-main); }
    h2 { font-family: var(--font-heading); font-size: 1.5rem; text-transform: uppercase; letter-spacing: 0.1em; color: var(--accent-primary); margin-bottom: 1rem; }
    p { font-size: 1.35rem; line-height: 1.6; color: var(--text-dull); max-width: 65ch; }
    .text-panel {
        max-height: 85vh;
        overflow-y: auto;
        padding-right: 1rem;
    }
    .text-panel::-webkit-scrollbar {
        width: 8px;
    }
    .text-panel::-webkit-scrollbar-thumb {
        background: rgba(255,255,255,0.2);
        border-radius: 4px;
    }
    .text-panel ul { margin: 0; padding-left: 1.4rem; color: var(--text-dull); }
    .text-panel li { margin-bottom: 0.45rem; font-size: 1.15rem; line-height: 1.5; font-family: var(--font-heading); font-weight: 500; letter-spacing: 0.01em; }

    /* LAYOUT: INTRO */
    .slide.type-intro .container {
        grid-template-columns: 1fr;
        text-align: center;
        align-content: center;
    }
    .slide.type-intro h1 {
        font-size: 5rem;
        background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* LAYOUT: EQUATION */
    .slide.type-equation .container {
        grid-template-columns: 1fr;
        text-align: center;
    }
    .equation-wrapper {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 20px;
        padding: 4rem;
        display: inline-block;
        margin: 2rem auto;
        box-shadow: 0 20px 50px rgba(0,0,0,0.3);
    }
    .math-display {
        font-family: var(--font-mono);
        font-size: 2.5rem;
        color: var(--accent-math);
    }

    /* LAYOUT: CONCLUSION */
    .slide.type-conclusion .container {
        grid-template-columns: 1fr;
        text-align: center;
        align-content: center;
    }
    .slide.type-conclusion h1 { color: var(--accent-success); }
    .slide.type-conclusion p { font-size: 1.8rem; margin: 0 auto; }

    /* VISUAL PANELS */
    .visual-panel {
        width: 100%;
        height: 80%;
        max-height: 600px;
        background: #1e293b;
        border-radius: 24px;
        overflow: hidden;
        position: relative;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
        display: flex;
        justify-content: center;
        align-items: center;
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    /* Gradient placeholder if no image */
    .visual-fallback {
        width: 100%;
        height: 100%;
        background: linear-gradient(45deg, #1e293b, #334155);
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .visual-icon {
        width: 80px;
        height: 80px;
        opacity: 0.2;
        fill: white;
    }

    /* ANIMATION UTILS */
    .fade-up { opacity: 0; animation: fadeUp 1s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
    .delay-1 { animation-delay: 0.1s; }
    .delay-2 { animation-delay: 0.2s; }
    .delay-3 { animation-delay: 0.3s; }

    @keyframes fadeUp {
        from { opacity: 0; transform: translateY(40px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
"""

# ---------- HTML SHELL ----------
HTML_SHELL = """<!DOCTYPE html>
<html lang=\"en\">
<head>
        <meta charset=\"UTF-8\">
        <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" >
    <title>DocuMorph Presentation — {build_stamp}</title>
    <link href=\"https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800\u0026family=Inter:wght@400;700;800\u0026family=JetBrains+Mono\u0026display=swap\" rel=\"stylesheet\">
        {style}
        <!-- MathJax for LaTeX rendering -->
        <script>
            window.MathJax = {{
                tex: {{ inlineMath: [[\"$\", \"$\"], [\"\\(\", \"\\)\"]], displayMath: [[\"$$\", \"$$\"], [\"\\[\", \"\\]\"]] }},
                svg: {{ fontCache: \"global\" }}
            }};
        </script>
        <script defer src=\"https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js\"></script>
</head>
<body>
    <!-- generated: {build_stamp} -->
        {content}
</body>
</html>
"""

def safe_get(data, key, default=""):
    """Safely retrieve data, returning default if missing or empty."""
    val = data.get(key)
    return val if val else default


def format_equation(raw: str) -> str:
    """Normalize common unicode/math text to LaTeX syntax for MathJax."""
    if not raw:
        return ""

    eq = raw

    replacements = {
        "∇": "\\nabla ", # Add space after nabla
        "π": "\\pi",
        "α": "\\alpha",
        "θ": "\\theta",
        "Θ": "\\Theta",
        "λ": "\\lambda",
        "μ": "\\mu",
        "Σ": "\\Sigma",
        "σ": "\\sigma",
        "·": "\\cdot",
        "⋅": "\\cdot",
        "∞": "\\infty",
        "√": "\\sqrt",
        "∫": "\\int",
        "−": "-",
    }
    for k, v in replacements.items():
        eq = eq.replace(k, v)

    # Clean up extra spaces
    eq = re.sub(r'\s+', ' ', eq).strip()

    # e^( ... )  => e^{ ... }
    eq = re.sub(r"e\^\s*\(([^)]+)\)", r"e^{\1}", eq)

    # -------------------------------------------------------
    # SUBSCRIPT FIXES for common patterns (e.g. θt -> \theta_t)
    # -------------------------------------------------------
    
    # 1. Handle t+1 case:  θt + 1  or θt+1 -> \theta_{t+1}
    # Matches: \theta followed by space? then t then space? then + then space? then 1
    eq = re.sub(r"(\\theta|\\alpha|x|y|J)\s*(t\s*\+\s*1)", r"\1_{t+1}", eq)
    
    # 2. Handle simple 't' subscript: θt -> \theta_t
    eq = re.sub(r"(\\theta|\\alpha|\\beta|x|y|J)\s*t\b", r"\1_t", eq)
    
    # 3. Handle numbers: x1 -> x_1
    eq = re.sub(r"([a-zA-Z\\][a-zA-Z]*)(\d+)", r"\1_{\2}", eq)
    
    # 4. Handle parens: J( \theta_t )
    eq = re.sub(r"J\(\s*(\\theta_[^)]+)\s*\)", r"J(\1)", eq)

    return eq


def as_bullets(text: str) -> str:
    """Convert a block of text into bullet points for readability."""
    if not text:
        return "<ul><li>No content available.</li></ul>"

    def normalize_for_dedupe(s: str) -> str:
        s = s.strip()
        # Remove common bullet markers / prefixes
        s = re.sub(r"^[\s\-\*\u2022\u25cf\u2013\u2014]+\s*", "", s)
        # Collapse whitespace
        s = re.sub(r"\s+", " ", s)
        # Trim trailing punctuation
        s = re.sub(r"[\s\.,;:]+$", "", s)
        return s.lower()

    cleaned = text.replace("\r\n", "\n").strip()

    # Prefer line-based bullets if the input already looks like bullet/line list
    lines = [ln.strip() for ln in cleaned.split("\n") if ln.strip()]
    looks_like_list = len(lines) >= 2

    if looks_like_list:
        parts = [re.sub(r"^[\s\-\*\u2022\u25cf\u2013\u2014]+\s*", "", ln).strip() for ln in lines]
    else:
        # Split into sentences (., !, ?) if it's a paragraph
        parts = [p.strip() for p in re.split(r"[\.!\?]+", cleaned) if p.strip()]

    if not parts:
        return f"<ul><li>{text}</li></ul>"

    # Robust dedupe: normalize whitespace/case/punctuation, and skip near-duplicates
    seen_keys: list[str] = []
    deduped: list[str] = []
    for p in parts:
        key = normalize_for_dedupe(p)
        if not key:
            continue

        is_duplicate = False
        for existing in seen_keys:
            if key == existing or key in existing or existing in key:
                is_duplicate = True
                break
        if is_duplicate:
            continue

        seen_keys.append(key)
        deduped.append(p)

    # Limit bullet count to a reasonable number (e.g., 8)
    deduped = deduped[:8]

    items = "".join(f"<li>{p}</li>" for p in deduped)
    return f"<ul>{items}</ul>"


def dedupe_sentences(text: str, max_sentences: int = 4) -> str:
    """Remove repeated sentences from a paragraph while preserving order."""
    if not text:
        return ""

    def normalize_for_dedupe(s: str) -> str:
        s = s.strip()
        s = re.sub(r"\s+", " ", s)
        s = re.sub(r"[\s\.,;:]+$", "", s)
        return s.lower()

    raw = text.replace("\r\n", "\n").strip()
    if not raw:
        return ""

    # First, split on typical sentence boundaries (.!?)
    parts: list[str] = []
    for m in re.finditer(r"[^\.!\?]+(?:[\.!\?]+|$)", raw):
        s = m.group(0).strip()
        if s:
            parts.append(s)

    # If no sentence boundaries found, try splitting on capital letters preceded by lowercase
    # (detects ".This" or ".The" patterns where punctuation wasn't separated)
    if len(parts) <= 1:
        parts = []
        for m in re.finditer(r"[a-z][A-Z][^\.!\?]*", raw):
            start = m.start()
            if start > 0 and raw[start-1] not in '.!? ':
                # Found a boundary like ".This" or "aB", split there
                pass
        # Fallback: split by capital letters at word boundaries (for corrupted text)
        candidates = re.split(r'(?<=[a-z])(?=[A-Z])', raw)
        if len(candidates) > 1:
            parts = [p.strip() for p in candidates if p.strip()]

    if not parts:
        parts = [raw]

    seen_keys: list[str] = []
    deduped: list[str] = []
    for p in parts:
        key = normalize_for_dedupe(p)
        if not key:
            continue
        is_duplicate = False
        for existing in seen_keys:
            if key == existing or key in existing or existing in key:
                is_duplicate = True
                break
        if is_duplicate:
            continue
        seen_keys.append(key)
        deduped.append(p)
        if max_sentences and len(deduped) >= max_sentences:
            break

    # Ensure each sentence ends with punctuation for clean rendering
    fixed: list[str] = []
    for s in deduped:
        s2 = re.sub(r"\s+", " ", s).strip()
        if s2 and s2[-1] not in ".!?":
            s2 += "."
        fixed.append(s2)

    return " ".join(fixed)


def generate_image_from_text(section: str, text: str, scene_id: int) -> str:
    """
    Generate high-quality AI images using Unsplash API with advanced semantic search.
    Multiple fallback strategies for maximum success rate.
    Returns base64 data URL for embedding in HTML.
    """
    import urllib.parse
    
    filename = ASSETS_DIR / f"scene_{scene_id}.jpg"
    
    # Generate primary semantic search query
    primary_query = generate_semantic_search_query(section, text)
    
    # Generate fallback query (broader terms)
    fallback_query = urllib.parse.quote(' '.join(section.lower().split()[:2]) + ' professional')
    
    # Try primary query first
    for attempt, search_query in enumerate([primary_query, fallback_query, 'technology%20innovation']):
        try:
            if attempt == 0:
                print(f"  Scene {scene_id}: Searching '{urllib.parse.unquote(search_query)}'")
            elif attempt == 1:
                print(f"    -> Trying fallback query...")
            else:
                print(f"    -> Using generic fallback...")
            
            unsplash_url = (
                f"https://api.unsplash.com/photos/random"
                f"?query={search_query}"
                f"&orientation=landscape"
                f"&w=600&h=400"
                f"&client_id={UNSPLASH_ACCESS_KEY}"
            )
            
            response = requests.get(unsplash_url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if 'urls' in data and 'regular' in data['urls']:
                    img_url = data['urls']['regular']
                    img_resp = requests.get(img_url, timeout=5)
                    if img_resp.status_code == 200:
                        filename.write_bytes(img_resp.content)
                        print(f"    [OK] High-quality image from Unsplash")
                        img_data = base64.b64encode(img_resp.content).decode('utf-8')
                        return f"data:image/jpeg;base64,{img_data}"
        except requests.Timeout:
            print(f"    [WARN] Timeout on attempt {attempt + 1}")
            continue
        except Exception as e:
            print(f"    [WARN] Error: {str(e)[:30]}")
            continue
    
    # Final fallback: Generate with PIL
    print(f"    [INFO] Generating custom visual with PIL")
    try:
        img = generate_pil_visual(section, scene_id)
        
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        img_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
        filename.write_bytes(buffer.getvalue())
        print(f"    [OK] Custom visual generated")
        return f"data:image/png;base64,{img_data}"
        
    except Exception as e:
        print(f"    [ERROR] PIL failed: {e}")
        return None


def generate_pil_visual(prompt: str, scene_id: int) -> Image.Image:
    """
    Generate a meaningful visual using PIL.
    Creates charts, diagrams, or colored panels based on content.
    """
    colors = [
        (255, 107, 107),   # Red
        (78, 205, 196),    # Teal
        (69, 183, 209),    # Blue
        (255, 160, 122),   # Light Salmon
        (152, 216, 200),   # Mint
        (247, 220, 111),   # Yellow
        (187, 143, 206),   # Purple
        (133, 193, 226),   # Light Blue
        (248, 184, 139),   # Peach
        (82, 193, 170),    # Green
    ]
    
    color = colors[scene_id % len(colors)]
    
    # Create base image
    img = Image.new('RGB', (600, 400), color=(15, 23, 42))  # Dark background
    draw = ImageDraw.Draw(img)
    
    # Add gradient effect with colored rectangles
    accent_color = color
    
    # Main colored panel
    draw.rectangle(
        [(50, 50), (550, 350)],
        fill=accent_color,
        outline=(255, 255, 255, 50),
        width=2
    )
    
    # Decorative circles
    draw.ellipse(
        [(80, 80), (180, 180)],
        fill=(*[int(c * 0.8) for c in accent_color],),
        outline=(255, 255, 255, 50),
        width=2
    )
    
    draw.ellipse(
        [(450, 280), (550, 380)],
        fill=(*[int(c * 1.1 if c < 200 else 255) for c in accent_color],),
        outline=(255, 255, 255, 50),
        width=2
    )
    
    # Add text
    text = prompt[:50]
    try:
        # Try to use a nice font
        font = ImageFont.truetype("arial.ttf", 18)
    except:
        font = ImageFont.load_default()
    
    # Wrap text
    wrapped = textwrap.fill(text, width=30)
    
    # Draw text in center
    bbox = draw.textbbox((0, 0), wrapped, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (600 - text_width) // 2
    y = (400 - text_height) // 2
    
    draw.text((x, y), wrapped, fill=(255, 255, 255), font=font, align='center')
    
    return img


def generate_semantic_search_query(section: str, text: str) -> str:
    """
    Advanced semantic query generation with domain intelligence and keyword extraction.
    Returns the most contextually relevant search term for professional images.
    """
    import urllib.parse
    
    # Technical visualization-focused keyword mapping (prioritize diagrams/charts over photos)
    domain_keywords = {
        # Computer Science (focus on diagrams, not robots/photos)
        'machine learning': 'data visualization chart analytics neural network diagram',
        'artificial intelligence': 'AI diagram neural network graph visualization',
        'neural network': 'network diagram connections nodes graph visualization',
        'gradient descent': 'mathematical 3D surface gradient optimization graph',
        'algorithm': 'flowchart diagram code visualization algorithm structure',
        'data structure': 'tree diagram graph data structure visualization',
        'database': 'database schema diagram ER diagram architecture',
        
        # Signal & Math (focus on technical graphs)
        'signal': 'waveform oscilloscope spectrum analyzer signal visualization',
        'fourier': 'frequency spectrum fourier transform graph waveform',
        'frequency': 'spectrum analyzer frequency graph audio waveform',
        'transform': 'mathematical graph transformation function visualization',
        'equation': 'mathematical formula graph whiteboard blackboard',
        'calculus': 'function graph curve calculus visualization plot',
        
        # Operating Systems (focus on system diagrams)
        'operating system': 'system architecture diagram computer infrastructure flowchart',
        'kernel': 'CPU architecture diagram system kernel structure',
        'process': 'process flowchart workflow system diagram',
        'thread': 'threading diagram parallel processing architecture',
        'memory': 'memory architecture diagram RAM system structure',
        'crash': 'system error diagram debugging warning visualization',
        
        # Project/Research terms (focus on professional diagrams)
        'problem': 'problem analysis diagram solution flowchart strategy',
        'background': 'research knowledge data books academic study',
        'objective': 'goal planning strategy diagram target visualization',
        'methodology': 'methodology flowchart workflow process diagram',
        'tools': 'development IDE programming workspace code editor',
        'implementation': 'code development programming implementation diagram',
        'testing': 'testing diagram quality assurance flowchart',
        'results': 'data visualization chart graph analytics results',
        'conclusion': 'summary results chart graph analytics',
        'introduction': 'presentation slide overview concept professional',
        'overview': 'dashboard analytics overview data visualization',
        'reference': 'academic papers research books bibliography',
        
        # Analysis terms (focus on data visualization)
        'analysis': 'data analytics dashboard chart graph visualization',
        'predict': 'predictive model graph forecast trend analytics',
        'detect': 'pattern detection diagram analysis visualization',
        'classify': 'classification categories organization sorting',
        'optimize': 'optimization performance improvement efficiency',
        'performance': 'speed performance metrics dashboard',
        
        # Software/Development
        'software': 'software development coding programming',
        'application': 'mobile app application interface screen',
        'interface': 'user interface UI design modern',
        'design': 'design prototype wireframe creative',
        'architecture': 'system architecture blueprint diagram',
        'framework': 'framework structure foundation building',
        'library': 'code library programming framework',
        
        # Security
        'security': 'cybersecurity protection shield secure',
        'encryption': 'encryption security lock cryptography',
        'authentication': 'login security access password',
        
        # Network
        'network': 'network connection cloud infrastructure',
        'cloud': 'cloud computing server technology',
        'distributed': 'distributed system network nodes',
        
        # General tech
        'technology': 'modern technology innovation digital',
        'innovation': 'innovation creative lightbulb idea',
        'research': 'research laboratory science experiment',
        'experiment': 'laboratory science experiment test',
        'development': 'software development coding workspace',
    }
    
    # Combine section and text for better context
    combined_text = f"{section} {text}".lower()
    
    # Find best matching domain keyword
    best_match = None
    max_score = 0
    
    for keyword, search_term in domain_keywords.items():
        if keyword in combined_text:
            # Prioritize longer, more specific matches
            score = len(keyword)
            if score > max_score:
                max_score = score
                best_match = search_term
    
    if best_match:
        return urllib.parse.quote(best_match)
    
    # Advanced keyword extraction: look for technical nouns
    words = text.split()
    technical_terms = []
    
    for i, word in enumerate(words[:30]):
        word_clean = word.lower().strip('.,;:!?()"\'')
        
        # Identify technical terms (longer words, capitalized, or with special chars)
        if len(word_clean) > 5 and word_clean not in [
            'this', 'that', 'these', 'those', 'about', 'which', 'where', 'when',
            'from', 'with', 'have', 'more', 'also', 'some', 'many', 'most',
            'the', 'and', 'for', 'are', 'but', 'not', 'very', 'can', 'will',
            'their', 'there', 'would', 'could', 'should', 'system', 'using',
            'includes', 'provides', 'designed', 'contains'
        ]:
            # Check if it's potentially technical
            if any(c.isupper() for c in word) or '_' in word or any(char.isdigit() for char in word):
                technical_terms.append(word_clean)
            elif word_clean in ['learning', 'training', 'testing', 'model', 'data', 
                               'analysis', 'processing', 'detection', 'prediction']:
                technical_terms.append(word_clean)
        
        if len(technical_terms) >= 2:
            break
    
    # Use extracted technical terms
    if technical_terms:
        return urllib.parse.quote(' '.join(technical_terms[:2]) + ' technology')
    
    # Extract any capitalized words (likely important concepts)
    capitalized = []
    for word in text.split()[:20]:
        if word and word[0].isupper() and len(word) > 4 and word not in ['The', 'This', 'That']:
            capitalized.append(word.lower())
        if len(capitalized) >= 2:
            break
    
    if capitalized:
        return urllib.parse.quote(' '.join(capitalized))
    
    # Final fallback: clean section name
    section_words = [w for w in section.lower().split() if len(w) > 3]
    if section_words:
        return urllib.parse.quote(' '.join(section_words[:2]) + ' professional')
    
    return 'technology innovation digital'


def get_visual_element(prompt: str, section: str, text: str, scene_id: int) -> str:
    """
    Try to generate an AI image, fallback to gradient placeholder.
    """
    # Use semantic search instead of generic prompt
    img_url = generate_image_from_text(section, text, scene_id)
    
    if img_url:
        return f'<img src="{img_url}" style="width:100%; height:100%; object-fit:cover; border-radius:16px;">'
    else:
        # Fallback: gradient placeholder with icon
        return f"""
    <div class="visual-fallback">
        <svg class="visual-icon" viewBox="0 0 24 24">
            <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/>
        </svg>
    </div>
    """


def generate_svg_placeholder(type_hint="visual"):
    """Generates a simple geometric SVG for the visual side."""
    # Just a simple abstract shape
    return f"""
    <div class="visual-fallback">
        <svg class="visual-icon" viewBox="0 0 24 24">
            <path d="M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.5 13.5l2.5 3.01L14.5 12l4.5 6H5l3.5-4.5z"/>
        </svg>
    </div>
    """

def render_intro(scene):
    section = safe_get(scene, "section", "Introduction")
    # Fallback title if section is empty
    title = heading_text = section if section else "Presentation"
    
    return f"""
    <div class="slide type-intro">
        <div class="container">
            <div>
                <h2 class="fade-up">DOCUMORPH PRESENTATION</h2>
                <h1 class="fade-up delay-1">{title}</h1>
                <p class="fade-up delay-2">Automated visual synthesis from structured documents.</p>
            </div>
        </div>
    </div>
    """

def render_content(scene):
    section = safe_get(scene, "section", "Topic")
    scene_id = scene.get("scene_id", 0)
    content_data = scene.get("content", {})
    text_content = safe_get(content_data, "text", "No content available.")
    
    # Use semantic search based on section + content
    visual_html = get_visual_element("", section, text_content, scene_id)
    bullets = as_bullets(text_content)

    return f"""
    <div class="slide type-content">
        <div class="container">
            <div class="text-panel">
                <h2 class="fade-up">{section}</h2>
                <h1 class="fade-up delay-1" style="font-size: 2.5rem; margin-bottom: 1.5rem;">Key Insights</h1>
                <div class="fade-up delay-2">{bullets}</div>
            </div>
            <div class="visual-panel fade-up delay-3">
                {visual_html}
            </div>
        </div>
    </div>
    """

def render_equation(scene):
    section = safe_get(scene, "section", "Mathematical Concept")
    content_data = scene.get("content", {})
    equation_raw = safe_get(content_data, "equation", "E = mc^2")
    equation = format_equation(equation_raw)
    description = safe_get(content_data, "text", "")

    return f"""
    <div class="slide type-equation">
        <div class="container">
            <div class="fade-up">
                <h2>{section}</h2>
                <div class="equation-wrapper">
                    <div class="math-display">$${equation}$$</div>
                </div>
                <p>{description}</p>
            </div>
        </div>
    </div>
    """

def render_conclusion(scene):
    content_data = scene.get("content", {})
    text_content = safe_get(content_data, "text", "Thank you for watching.")
    text_content = dedupe_sentences(text_content, max_sentences=4)
    
    return f"""
    <div class="slide type-conclusion">
        <div class="container">
            <div>
                <h2 class="fade-up">SUMMARY</h2>
                <h1 class="fade-up delay-1">Conclusion</h1>
                <p class="fade-up delay-2">{text_content}</p>
            </div>
        </div>
    </div>
    """


def main():
    build_stamp = datetime.now().isoformat(timespec="seconds")
    if not SCENE_FILE.exists():
        # Fallback for testing if no scene file exists
        print("Warning: scenes.json not found. Using Mock Data.")
        scenes = [
            {"section": "Project Overview", "unit_type": "intro", "content": {}},
            {"section": "Methodology", "unit_type": "text", "content": {"text": "Our system uses advanced NLP to parse PDF documents into structured scene graphs."}},
            {"section": "Core Math", "unit_type": "equation", "content": {"equation": "L = \\frac{1}{2} \\rho v^2 S C_L", "text": "The lift equation is fundamental to aerodynamics."}},
            {"section": "Next Steps", "unit_type": "conclusion", "content": {"text": "We are scaling the model to handle multi-modal inputs."}}
        ]
    else:
        try:
            data = json.loads(SCENE_FILE.read_text(encoding="utf-8"))
            scenes = data.get("scenes", [])
        except Exception as e:
            print(f"Error reading scene file: {e}")
            return

    slides_html = ""
    
    for i, scene in enumerate(scenes):
        unit_type = scene.get("unit_type", "text")
        
        # Override first slide as intro if needed, or check unit_type
        if i == 0 and unit_type == "intro":
            slides_html += render_intro(scene)
        elif unit_type == "intro":
            # Just incase an intro appears later or explicit type
            slides_html += render_intro(scene)
        elif unit_type == "equation":
            slides_html += render_equation(scene)
        elif unit_type == "conclusion" or "conclusion" in safe_get(scene, "section", "").lower():
            slides_html += render_conclusion(scene)
        else:
            # Default to content slide (text + visual)
            slides_html += render_content(scene)

    final_output = HTML_SHELL.format(style=STYLE, content=slides_html, build_stamp=build_stamp)
    
    OUTPUT_FILE.write_text(final_output, encoding="utf-8")
    print(f"[SUCCESS] Deck generated at: {OUTPUT_FILE}")
    
    # Also copy to outputs/slides for consistency with editor
    outputs_dir = PROJECT_ROOT / "outputs" / "slides"
    outputs_dir.mkdir(parents=True, exist_ok=True)
    outputs_deck = outputs_dir / "deck.html"
    outputs_deck.write_text(final_output, encoding="utf-8")
    print(f"[SUCCESS] Deck also saved to: {outputs_deck}")

if __name__ == "__main__":
    main()

