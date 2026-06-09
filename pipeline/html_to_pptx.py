"""Convert HTML deck to PowerPoint PPTX format."""

import re
import base64
from pathlib import Path
from io import BytesIO
from bs4 import BeautifulSoup
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from PIL import Image


def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def parse_image(img_tag, base_dir):
    """Extract image data from img tag (base64 or file path)."""
    src = img_tag.get('src', '')
    
    # Check for base64 data
    if src.startswith('data:image'):
        match = re.match(r'data:image/(\w+);base64,(.+)', src)
        if match:
            img_format, base64_data = match.groups()
            try:
                return base64.b64decode(base64_data), img_format, None
            except:
                return None, None, None
    
    # Check for file path (relative to base_dir)
    if src and not src.startswith('http'):
        # Try slide_renderer/assets directory (where images are saved)
        assets_dir = base_dir / "slide_renderer" / "assets"
        
        # Try to extract scene number from src or use filename
        if 'scene_' in src:
            # Extract scene number
            scene_match = re.search(r'scene_(\d+)', src)
            if scene_match:
                scene_num = scene_match.group(1)
                img_path = assets_dir / f"scene_{scene_num}.jpg"
                if img_path.exists():
                    return None, None, img_path
        
        # Try filename directly
        img_filename = Path(src).name
        img_path = assets_dir / img_filename
        if img_path.exists():
            return None, None, img_path
        
        # Try absolute path
        if Path(src).exists():
            return None, None, Path(src)
    
    return None, None, None


def extract_text_from_element(element):
    """Extract clean text from HTML element, handling MathJax."""
    if element is None:
        return ""
    
    # Check if it's a MathJax equation
    text = str(element)
    if '$$' in text or '\\(' in text or '\\[' in text or '\\' in text:
        # Extract LaTeX equation - handle multiple formats
        math_match = re.search(r'\$\$([^$]+)\$\$|\\\[([^\]]+)\\\]|\\\(([^\)]+)\\\)', text)
        if math_match:
            equation = math_match.group(1) or math_match.group(2) or math_match.group(3)
            return equation.strip()
        # Also try to extract from math-display class
        if 'math-display' in text:
            # Extract content between tags
            inner_match = re.search(r'<[^>]*class="math-display"[^>]*>(.*?)</[^>]+>', text, re.DOTALL)
            if inner_match:
                return inner_match.group(1).strip()
    
    # Get text content, removing script and style tags
    for script in element(["script", "style"]):
        script.decompose()
    
    text = element.get_text(separator=' ', strip=True)
    return text


def html_to_pptx(html_path, output_path):
    """Convert HTML deck to PPTX presentation."""
    # Read HTML file
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Find all slides
    slides = soup.find_all('div', class_='slide')
    
    if not slides:
        raise ValueError("No slides found in HTML")
    
    # Get base directory for image resolution
    base_dir = Path(html_path).parent.parent
    
    # Create PowerPoint presentation
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Color scheme from HTML
    bg_dark = RGBColor(15, 23, 42)  # #0f172a
    text_main = RGBColor(248, 250, 252)  # #f8fafc
    text_dull = RGBColor(148, 163, 184)  # #94a3b8
    accent_primary = RGBColor(56, 189, 248)  # #38bdf8
    accent_secondary = RGBColor(129, 140, 248)  # #818cf8
    accent_math = RGBColor(244, 114, 182)  # #f472b6
    accent_success = RGBColor(52, 211, 153)  # #34d399
    
    for slide_div in slides:
        slide_type = ''
        for cls in slide_div.get('class', []):
            if cls.startswith('type-'):
                slide_type = cls.replace('type-', '')
                break
        
        # Create blank slide
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
        
        # Set background
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = bg_dark
        
        # Process based on slide type
        if slide_type == 'intro':
            process_intro_slide(slide, slide_div, text_main, accent_primary, accent_secondary)
        elif slide_type == 'equation':
            process_equation_slide(slide, slide_div, text_main, accent_math)
        elif slide_type == 'conclusion':
            process_conclusion_slide(slide, slide_div, text_main, accent_success)
        else:
            process_content_slide(slide, slide_div, text_main, text_dull, accent_primary, base_dir)
    
    # Save presentation
    prs.save(output_path)
    print(f"PPTX saved: {output_path}")


def process_intro_slide(slide, slide_div, text_color, accent1, accent2):
    """Process introduction slide."""
    container = slide_div.find('div', class_='container')
    if not container:
        return
    
    h1 = container.find('h1')
    h2 = container.find('h2')
    p = container.find('p')
    
    # Title
    if h1:
        title_text = extract_text_from_element(h1)
        title_box = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(1.5))
        title_frame = title_box.text_frame
        title_frame.text = title_text
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(48)
        title_para.font.bold = True
        title_para.font.color.rgb = accent1
        title_para.alignment = PP_ALIGN.CENTER
    
    # Subtitle
    if h2:
        subtitle_text = extract_text_from_element(h2)
        subtitle_box = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(8), Inches(0.8))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.text = subtitle_text
        subtitle_para = subtitle_frame.paragraphs[0]
        subtitle_para.font.size = Pt(18)
        subtitle_para.font.color.rgb = accent2
        subtitle_para.alignment = PP_ALIGN.CENTER
    
    # Description
    if p:
        desc_text = extract_text_from_element(p)
        desc_box = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(8), Inches(1))
        desc_frame = desc_box.text_frame
        desc_frame.text = desc_text
        desc_para = desc_frame.paragraphs[0]
        desc_para.font.size = Pt(20)
        desc_para.font.color.rgb = text_color
        desc_para.alignment = PP_ALIGN.CENTER


def process_equation_slide(slide, slide_div, text_color, accent_math):
    """Process equation slide."""
    container = slide_div.find('div', class_='container')
    if not container:
        return
    
    h2 = container.find('h2')
    equation_wrapper = container.find('div', class_='equation-wrapper')
    p = container.find('p')
    
    # Section title
    if h2:
        section_text = extract_text_from_element(h2)
        section_box = slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(0.6))
        section_frame = section_box.text_frame
        section_frame.text = section_text
        section_para = section_frame.paragraphs[0]
        section_para.font.size = Pt(16)
        section_para.font.color.rgb = text_color
        section_para.alignment = PP_ALIGN.CENTER
    
    # Equation
    if equation_wrapper:
        math_display = equation_wrapper.find('div', class_='math-display')
        if math_display:
            equation_text = extract_text_from_element(math_display)
            # Clean up LaTeX formatting for display - keep some formatting for readability
            equation_text = equation_text.replace('$$', '').replace('$', '').strip()
            # Replace common LaTeX commands with readable equivalents
            # Keep spacing for readability
            equation_text = equation_text.replace('\\nabla', '∇').replace('\\alpha', 'α')
            equation_text = equation_text.replace('\\theta', 'θ').replace('\\pi', 'π').replace('\\int', '∫')
            equation_text = equation_text.replace('\\frac', '/').replace('\\cdot', '·')
            equation_text = equation_text.replace('\\sum', 'Σ').replace('\\partial', '∂')
            equation_text = equation_text.replace('\\lambda', 'λ').replace('\\mu', 'μ')
            equation_text = equation_text.replace('\\sigma', 'σ').replace('\\Sigma', 'Σ')
            # Clean up braces but preserve spacing
            equation_text = re.sub(r'\{([^}]+)\}', r'\1', equation_text)
            equation_text = re.sub(r'\s+', ' ', equation_text).strip()
            
            # Determine font size based on equation length
            eq_length = len(equation_text)
            if eq_length > 60:
                font_size = Pt(20)
            elif eq_length > 40:
                font_size = Pt(24)
            elif eq_length > 25:
                font_size = Pt(28)
            else:
                font_size = Pt(32)
            
            # Create equation box with word wrap enabled and auto-fit
            eq_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(8.4), Inches(2.5))
            eq_frame = eq_box.text_frame
            eq_frame.word_wrap = True
            eq_frame.auto_size = None  # Disable auto-size to prevent overflow
            eq_frame.margin_left = Inches(0.2)
            eq_frame.margin_right = Inches(0.2)
            eq_frame.margin_top = Inches(0.1)
            eq_frame.margin_bottom = Inches(0.1)
            
            eq_frame.text = equation_text
            eq_para = eq_frame.paragraphs[0]
            eq_para.font.size = font_size
            eq_para.font.bold = True
            eq_para.font.color.rgb = accent_math
            eq_para.alignment = PP_ALIGN.CENTER
            eq_para.space_after = Pt(0)
            
            # If text is still too long, try to break it into multiple lines
            if eq_length > 50:
                # Try to split on operators
                parts = re.split(r'(\s*[=+\-*/]\s*)', equation_text)
                if len(parts) > 2:
                    # Create a two-line equation
                    mid = len(parts) // 2
                    line1 = ''.join(parts[:mid])
                    line2 = ''.join(parts[mid:])
                    eq_frame.clear()
                    p1 = eq_frame.paragraphs[0]
                    p1.text = line1.strip()
                    p1.font.size = font_size
                    p1.font.bold = True
                    p1.font.color.rgb = accent_math
                    p1.alignment = PP_ALIGN.CENTER
                    p2 = eq_frame.add_paragraph()
                    p2.text = line2.strip()
                    p2.font.size = font_size
                    p2.font.bold = True
                    p2.font.color.rgb = accent_math
                    p2.alignment = PP_ALIGN.CENTER
                    p2.space_after = Pt(0)
    
    # Description
    if p:
        desc_text = extract_text_from_element(p)
        desc_box = slide.shapes.add_textbox(Inches(1), Inches(5.5), Inches(8), Inches(1))
        desc_frame = desc_box.text_frame
        desc_frame.text = desc_text
        desc_para = desc_frame.paragraphs[0]
        desc_para.font.size = Pt(18)
        desc_para.font.color.rgb = text_color
        desc_para.alignment = PP_ALIGN.CENTER


def process_conclusion_slide(slide, slide_div, text_color, accent_success):
    """Process conclusion slide."""
    container = slide_div.find('div', class_='container')
    if not container:
        return
    
    h1 = container.find('h1')
    h2 = container.find('h2')
    p = container.find('p')
    
    # Title
    if h2:
        title_text = extract_text_from_element(h2)
        title_box = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(8), Inches(0.8))
        title_frame = title_box.text_frame
        title_frame.text = title_text
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(20)
        title_para.font.color.rgb = accent_success
        title_para.alignment = PP_ALIGN.CENTER
    
    if h1:
        main_title = extract_text_from_element(h1)
        main_box = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(1))
        main_frame = main_box.text_frame
        main_frame.text = main_title
        main_para = main_frame.paragraphs[0]
        main_para.font.size = Pt(40)
        main_para.font.bold = True
        main_para.font.color.rgb = accent_success
        main_para.alignment = PP_ALIGN.CENTER
    
    # Content
    if p:
        content_text = extract_text_from_element(p)
        content_box = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(8), Inches(2))
        content_frame = content_box.text_frame
        content_frame.text = content_text
        content_para = content_frame.paragraphs[0]
        content_para.font.size = Pt(22)
        content_para.font.color.rgb = text_color
        content_para.alignment = PP_ALIGN.CENTER
        content_para.space_after = Pt(12)


def process_content_slide(slide, slide_div, text_color, text_dull, accent_primary, base_dir):
    """Process content slide with text and image."""
    container = slide_div.find('div', class_='container')
    if not container:
        return
    
    text_panel = container.find('div', class_='text-panel')
    visual_panel = container.find('div', class_='visual-panel')
    
    # Left side: Text content
    if text_panel:
        h2 = text_panel.find('h2')
        h1 = text_panel.find('h1')
        ul = text_panel.find('ul')
        
        y_pos = 0.8
        
        # Section title
        if h2:
            section_text = extract_text_from_element(h2)
            section_box = slide.shapes.add_textbox(Inches(0.5), Inches(y_pos), Inches(4.5), Inches(0.5))
            section_frame = section_box.text_frame
            section_frame.text = section_text
            section_para = section_frame.paragraphs[0]
            section_para.font.size = Pt(14)
            section_para.font.color.rgb = accent_primary
            section_para.font.bold = True
            y_pos += 0.6
        
        # Main heading
        if h1:
            heading_text = extract_text_from_element(h1)
            heading_box = slide.shapes.add_textbox(Inches(0.5), Inches(y_pos), Inches(4.5), Inches(0.8))
            heading_frame = heading_box.text_frame
            heading_frame.text = heading_text
            heading_para = heading_frame.paragraphs[0]
            heading_para.font.size = Pt(28)
            heading_para.font.bold = True
            heading_para.font.color.rgb = text_color
            y_pos += 1.0
        
        # Bullet points
        if ul:
            bullets = ul.find_all('li')
            bullet_box = slide.shapes.add_textbox(Inches(0.5), Inches(y_pos), Inches(4.5), Inches(4))
            bullet_frame = bullet_box.text_frame
            bullet_frame.word_wrap = True
            
            for i, li in enumerate(bullets[:6]):  # Limit to 6 bullets
                bullet_text = extract_text_from_element(li)
                if bullet_text:
                    if i == 0:
                        bullet_frame.text = f"• {bullet_text}"
                        para = bullet_frame.paragraphs[0]
                    else:
                        para = bullet_frame.add_paragraph()
                        para.text = f"• {bullet_text}"
                    
                    para.font.size = Pt(16)
                    para.font.color.rgb = text_dull
                    para.space_after = Pt(8)
    
    # Right side: Image
    if visual_panel:
        img = visual_panel.find('img')
        if img:
            img_data, img_format, img_path = parse_image(img, base_dir)
            
            # Try to add image from file path first
            if img_path and img_path.exists():
                try:
                    slide.shapes.add_picture(
                        str(img_path),
                        Inches(5.5),
                        Inches(1),
                        Inches(4),
                        Inches(5)
                    )
                except Exception as e:
                    print(f"Warning: Could not add image from file: {e}")
            # Try base64 data
            elif img_data:
                try:
                    # Save image temporarily
                    img_obj = Image.open(BytesIO(img_data))
                    temp_path = Path(__file__).parent / "temp_image.png"
                    img_obj.save(temp_path)
                    
                    # Add image to slide
                    slide.shapes.add_picture(
                        str(temp_path),
                        Inches(5.5),
                        Inches(1),
                        Inches(4),
                        Inches(5)
                    )
                    
                    # Clean up
                    temp_path.unlink()
                except Exception as e:
                    print(f"Warning: Could not add image from base64: {e}")
                    # Fallback: create a colored rectangle
                    visual_shape = slide.shapes.add_shape(
                        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                        Inches(5.5),
                        Inches(1),
                        Inches(4),
                        Inches(5)
                    )
                    visual_shape.fill.solid()
                    visual_shape.fill.fore_color.rgb = RGBColor(30, 41, 59)
                    visual_shape.line.fill.background()
            else:
                # Fallback: create a colored rectangle
                visual_shape = slide.shapes.add_shape(
                    MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                    Inches(5.5),
                    Inches(1),
                    Inches(4),
                    Inches(5)
                )
                visual_shape.fill.solid()
                visual_shape.fill.fore_color.rgb = RGBColor(30, 41, 59)
                visual_shape.line.fill.background()


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python html_to_pptx.py <input.html> <output.pptx>")
        sys.exit(1)
    
    html_path = Path(sys.argv[1])
    pptx_path = Path(sys.argv[2])
    
    html_to_pptx(html_path, pptx_path)

