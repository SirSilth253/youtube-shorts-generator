from PIL import Image, ImageDraw, ImageFont
import os
import random

def create_cyberpunk_banner(output_path):
    width, height = 2560, 1440
    img = Image.new('RGB', (width, height), color=(5, 5, 10))
    draw = ImageDraw.Draw(img)
    
    # Glitch Lines
    for _ in range(30):
        y = random.randint(0, height)
        w = random.randint(100, width)
        h = random.randint(1, 10)
        c = (0, 255, 255) if random.random() > 0.5 else (255, 0, 255)
        draw.rectangle([0, y, w, y+h], fill=c)

    text = "THE RMX PROTOCOL"
    try:
        # Try a bigger font if possible
        font = ImageFont.truetype("arial.ttf", 200)
    except:
        font = ImageFont.load_default()

    # Glitch Text
    x, y = 300, 600
    draw.text((x-5, y), text, font=font, fill=(0, 255, 255))
    draw.text((x+5, y), text, font=font, fill=(255, 0, 255))
    draw.text((x, y), text, font=font, fill=(255, 255, 255))
    
    sub = "VIRAL INTELLIGENCE UNIT"
    try:
        sfont = ImageFont.truetype("arial.ttf", 80)
    except:
        sfont = ImageFont.load_default()
    draw.text((x + 100, y + 250), sub, font=sfont, fill=(200, 200, 200))
    
    img.save(output_path)
    print(f"Banner saved: {output_path}")

def create_watermark(output_path):
    s = 300
    img = Image.new('RGBA', (s, s), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    
    # Box
    draw.rectangle([0,0,s,s], fill=(0,0,0,240), outline=(0,255,255), width=10)
    
    text = "RMX"
    try:
        font = ImageFont.truetype("arial.ttf", 150)
    except:
        font = ImageFont.load_default()
        
    draw.text((30, 70), text, font=font, fill=(255,255,255))
    
    draw.polygon([(100, 220), (200, 220), (150, 280)], fill=(255, 0, 50)) # Red arrow
    
    img.save(output_path)
    print(f"Watermark saved: {output_path}")

if __name__ == "__main__":
    create_cyberpunk_banner("rmx_banner.png")
    create_watermark("rmx_watermark.png")
