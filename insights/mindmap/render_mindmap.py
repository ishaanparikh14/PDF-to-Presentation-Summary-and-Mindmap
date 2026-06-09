"""Generate a beautiful PNG visualization of the mind map."""

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

MINDMAP_JSON = Path(__file__).parent / "mindmap.json"
OUTPUT_PNG = Path(__file__).parent / "mindmap.png"


def load_mindmap(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_system_font(size):
    """Load system font with fallback."""
    try:
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", size)  # Bold
    except:
        try:
            return ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", size)
        except:
            try:
                return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)
            except:
                return ImageFont.load_default()


def wrap_text(text, font, max_width):
    """Wrap text to fit within max_width."""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = font.getbbox(test_line)
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(" ".join(current_line))
    
    return lines


def get_node_color(depth):
    """Return color based on hierarchy depth."""
    colors = [
        (75, 110, 175),       # Muted royal blue (root)
        (205, 90, 75),        # Coral red (L1)
        (80, 150, 110),       # Emerald green (L2)
        (220, 130, 50),       # Amber (L3)
    ]
    return colors[min(depth, len(colors) - 1)]


def get_branch_palette():
    """Vivid palette for top-level branches."""
    return [
        (76, 132, 255),   # Sapphire
        (255, 120, 120),  # Coral rose
        (120, 205, 120),  # Fresh green
        (255, 190, 92),   # Marigold
        (155, 120, 255),  # Violet
        (255, 140, 200),  # Pink glow
        (120, 210, 230),  # Aqua
    ]


def get_fill_color(depth):
    """Return fill color with subtle gradients."""
    fills = [
        (255, 252, 245),      # Cream (root)
        (255, 245, 245),      # Light pink (L1)
        (245, 255, 250),      # Mint (L2)
        (255, 250, 240),      # Floral white (L3)
    ]
    return fills[min(depth, len(fills) - 1)]


def blend_color(a, b, t):
    """Linear blend of two RGB colors."""
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def jitter_line(draw, start, end, color, width, seed):
    """Draw a slightly wavy line to mimic hand-drawn strokes."""
    rng = random.Random(seed)
    steps = 16
    points = []
    for i in range(steps + 1):
        t = i / steps
        x = start[0] + (end[0] - start[0]) * t
        y = start[1] + (end[1] - start[1]) * t
        jitter = max(width, 3)
        x += rng.uniform(-jitter, jitter)
        y += rng.uniform(-jitter, jitter)
        points.append((x, y))
    draw.line(points, fill=color, width=width, joint="curve")


def scatter_doodles(draw, width, height, count=120, seed=7):
    """Scatter small pastel doodles around the canvas for a lively feel."""
    rng = random.Random(seed)
    palette = [
        (255, 221, 140),  # Warm yellow
        (150, 220, 255),  # Sky blue
        (180, 240, 200),  # Mint
        (255, 200, 220),  # Blush
        (210, 200, 255),  # Lavender
    ]
    for _ in range(count):
        x = rng.randint(40, width - 40)
        y = rng.randint(40, height - 40)
        size = rng.randint(6, 14)
        c = palette[rng.randint(0, len(palette) - 1)]
        shape = rng.choice(["circle", "dash", "spark"])
        if shape == "circle":
            draw.ellipse([x - size, y - size, x + size, y + size], outline=c, width=2)
        elif shape == "dash":
            draw.line([x - size, y, x + size, y], fill=c, width=3)
        else:  # spark
            draw.line([x - size, y, x + size, y], fill=c, width=2)
            draw.line([x, y - size, x, y + size], fill=c, width=2)


def create_vertical_gradient(width, height, top_color, bottom_color):
    """Create a vertical gradient image and resize to target width."""
    grad = Image.new("RGB", (1, height))
    for y in range(height):
        t = y / max(height - 1, 1)
        grad.putpixel((0, y), blend_color(top_color, bottom_color, t))
    return grad.resize((width, height))


def compute_branch_colors(nodes):
    """Assign consistent colors per top-level branch (depth 1)."""
    palette = get_branch_palette()
    branch_roots = {}
    branch_colors = {}

    # Identify depth-1 nodes in encounter order
    for idx, node in enumerate(nodes):
        if node["depth"] == 1:
            branch_roots[idx] = palette[len(branch_roots) % len(palette)]

    def color_for(idx):
        node = nodes[idx]
        # Root node: default root color
        if node["depth"] == 0:
            return get_node_color(0)

        # Walk up to depth-1 ancestor
        cur = idx
        while nodes[cur]["depth"] > 1 and nodes[cur]["parent_idx"] is not None:
            cur = nodes[cur]["parent_idx"]

        # If depth-1 ancestor exists, use its palette color
        if nodes[cur]["depth"] == 1 and cur in branch_roots:
            return branch_roots[cur]

        # Fallback to depth-based color
        return get_node_color(nodes[idx]["depth"])

    for i in range(len(nodes)):
        branch_colors[i] = color_for(i)

    return branch_colors


def calculate_positions(mindmap, width, height, center):
    """Calculate positions for all nodes using radial layout."""
    nodes = []
    
    def traverse(node, depth, parent_pos, angle_range, parent_idx=None):
        node_id = len(nodes)
        
        # Calculate position based on depth and angle
        if depth == 0:
            pos = center
        else:
            radius = 150 + depth * 200
            mid_angle = (angle_range[0] + angle_range[1]) / 2
            pos = (
                int(center[0] + radius * math.cos(mid_angle)),
                int(center[1] + radius * math.sin(mid_angle))
            )
        
        text = node.get("topic", node.get("root", "Node"))
        font = get_system_font(32 - depth * 4) if depth < 4 else get_system_font(18)
        
        # Wrap text and calculate dimensions
        lines = wrap_text(text, font, 200 - depth * 30)
        line_heights = [font.getbbox(line)[3] - font.getbbox(line)[1] for line in lines]
        text_height = sum(line_heights) + (len(lines) - 1) * 3
        text_width = max((font.getbbox(line)[2] - font.getbbox(line)[0]) for line in lines)
        
        padding_x = 16 if depth > 0 else 20
        padding_y = 12
        
        node_data = {
            "id": node_id,
            "text": text,
            "depth": depth,
            "pos": pos,
            "lines": lines,
            "line_heights": line_heights,
            "text_width": text_width,
            "text_height": text_height,
            "padding_x": padding_x,
            "padding_y": padding_y,
            "font": font,
            "parent_idx": parent_idx,
            "children_idx": []
        }
        nodes.append(node_data)
        
        # Process children
        children = node.get("children", [])
        if children:
            angle_step = (angle_range[1] - angle_range[0]) / max(len(children), 1)
            for i, child in enumerate(children):
                child_start = angle_range[0] + i * angle_step
                child_end = child_start + angle_step
                child_idx = traverse(child, depth + 1, pos, (child_start, child_end), node_id)
                node_data["children_idx"].append(child_idx)
        
        return node_id
    
    root = mindmap
    traverse(root, 0, center, (0, 2 * math.pi))
    return nodes


def draw_mindmap(mindmap, output_path):
    """Draw and save the mindmap as PNG."""
    width, height = 2800, 2000
    center = (width // 2, height // 2)
    
    # Create image with vibrant background gradient
    img = Image.new("RGB", (width, height), (248, 250, 252))
    bg = create_vertical_gradient(width, height, (244, 248, 255), (255, 244, 252))
    img.paste(bg)
    draw = ImageDraw.Draw(img)

    # Soft vignette glow around center
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_radius = 480
    glow_bbox = [center[0] - glow_radius, center[1] - glow_radius, center[0] + glow_radius, center[1] + glow_radius]
    glow_color = (255, 255, 255, 70)
    glow_draw.ellipse(glow_bbox, fill=glow_color)
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img)

    # Playful doodles across background
    scatter_doodles(draw, width, height, count=140, seed=11)
    
    # Calculate positions
    nodes = calculate_positions(mindmap, width, height, center)
    branch_colors = compute_branch_colors(nodes)
    
    # Draw connections first (so they appear behind nodes)
    for idx, node in enumerate(nodes):
        if node["parent_idx"] is not None:
            parent = nodes[node["parent_idx"]]
            start = parent["pos"]
            end = node["pos"]

            base_color = branch_colors.get(idx, get_node_color(node["depth"]))
            lighter = blend_color(base_color, (255, 255, 255), 0.3)

            # Hand-drawn styled strokes
            jitter_seed = idx * 97 + 13
            jitter_line(draw, start, end, base_color, width=7, seed=jitter_seed)
            jitter_line(draw, start, end, lighter, width=3, seed=jitter_seed + 1)

            # Soft glow at midpoint
            mid_x = (start[0] + end[0]) // 2
            mid_y = (start[1] + end[1]) // 2
            draw.ellipse([mid_x - 5, mid_y - 5, mid_x + 5, mid_y + 5], fill=lighter)
    
    # Draw nodes (in reverse order so children are on top)
    for idx, node in reversed(list(enumerate(nodes))):
        depth = node["depth"]
        pos = node["pos"]
        lines = node["lines"]
        line_heights = node["line_heights"]
        text_width = node["text_width"]
        text_height = node["text_height"]
        padding_x = node["padding_x"]
        padding_y = node["padding_y"]
        font = node["font"]
        
        # Node box
        padding_x_extra = 4 if depth == 0 else 0
        padding_y_extra = 4 if depth == 0 else 0
        
        x1 = pos[0] - (text_width // 2 + padding_x + padding_x_extra)
        y1 = pos[1] - (text_height // 2 + padding_y + padding_y_extra)
        x2 = pos[0] + (text_width // 2 + padding_x + padding_x_extra)
        y2 = pos[1] + (text_height // 2 + padding_y + padding_y_extra)
        
        # Draw subtle shadow
        shadow_offset = 3 if depth == 0 else 2
        shadow_color = (200, 200, 210, 128)
        draw.rounded_rectangle(
            [x1 + shadow_offset, y1 + shadow_offset, x2 + shadow_offset, y2 + shadow_offset], 
            radius=14 if depth == 0 else 10, 
            fill=(220, 220, 225)
        )
        
        # Fill and outline
        base_fill = get_fill_color(depth)
        accent = branch_colors.get(idx, get_node_color(depth))
        fill_color = blend_color(base_fill, accent, 0.35 if depth > 0 else 0.2)
        outline_color = blend_color(accent, (20, 20, 30), 0.15)
        outline_width = 4 if depth == 0 else 3
        
        draw.rounded_rectangle(
            [x1, y1, x2, y2], 
            radius=14 if depth == 0 else 10, 
            fill=fill_color, 
            outline=outline_color, 
            width=outline_width
        )
        
        # Text
        text_color = (30, 30, 40) if depth == 0 else (40, 40, 50)
        y_text = y1 + padding_y
        for line, lh in zip(lines, line_heights):
            line_width = font.getbbox(line)[2] - font.getbbox(line)[0]
            draw.text((pos[0] - line_width // 2, y_text), line, fill=text_color, font=font)
            y_text += lh + 3
    
    img.save(output_path)
    print(f"Mind map PNG saved: {output_path}")


def main():
    mindmap = load_mindmap(MINDMAP_JSON)
    draw_mindmap(mindmap, OUTPUT_PNG)


if __name__ == "__main__":
    main()
