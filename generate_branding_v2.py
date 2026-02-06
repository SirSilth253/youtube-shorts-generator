from PIL import Image, ImageDraw, ImageFont
import os
import random

def create_cyberpunk_banner_v2(output_path):
    width, height = 2560, 1440
    # Deep dark background (Void)
    img = Image.new('RGB', (width, height), color=(0, 0, 5)) 
    draw = ImageDraw.Draw(img)
    
    # 1. Background Grid (Circuit board vibe)
    step = 100
    for x in range(0, width, step):
        draw.line([(x, 0), (x, height)], fill=(20, 20, 40), width=2)
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=(20, 20, 40), width=2)
        
    # 2. Random Circuit Traces (Cyan/Magenta)
    for _ in range(20):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = x1 + random.randint(-500, 500)
        y2 = y1 # Horizontal lines look more "tech"
        c = (0, 255, 255) if random.random() > 0.5 else (255, 0, 150)
        draw.line([(x1, y1), (x2, y2)], fill=c, width=random.randint(1, 4))
        # Add a "node" at the end
        draw.ellipse([x2-5, y2-5, x2+5, y2+5], fill=c)

    # 3. Text "THE RMX PROTOCOL" matched to Logo logic
    text = "THE RMX PROTOCOL"
    try:
        font = ImageFont.truetype("arial.ttf", 220)
        sub_font = ImageFont.truetype("arial.ttf", 90)
    except:
        font = ImageFont.load_default()
        sub_font = ImageFont.load_default()

    # Center Text
    try:
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        text_w = right - left
        text_h = bottom - top
    except:
        text_w, text_h = 1000, 200

    cx, cy = width//2 - text_w//2, height//2 - text_h//2
    
    # Glitch Layers (Offset)
    # Magenta Left
    draw.text((cx-10, cy), text, font=font, fill=(255, 0, 150))
    # Cyan Right
    draw.text((cx+10, cy), text, font=font, fill=(0, 255, 255))
    # White Top
    draw.text((cx, cy), text, font=font, fill=(255, 255, 255))
    
    # 4. Scanlines (Overlay stripes)
    for y in range(0, height, 8):
        # We can't do alpha blend easily on RGB image with Draw unless we use separate layers
        # Simple hack: draw thin dark lines
        draw.line([(0, y), (width, y)], fill=(0, 0, 0), width=1)

    # Subtitle
    sub = "VIRAL INTELLIGENCE UNIT"
    try:
        left, top, right, bottom = draw.textbbox((0, 0), sub, font=sub_font)
        sub_w = right - left
    except:
        sub_w = 400
        
    sx = width//2 - sub_w//2
    draw.text((sx, cy + 300), sub, font=sub_font, fill=(200, 200, 200))
    
    img.save(output_path)
    print(f"Banner V2 saved: {output_path}")

if __name__ == "__main__":
    create_cyberpunk_banner_v2("rmx_banner_v2.png")
