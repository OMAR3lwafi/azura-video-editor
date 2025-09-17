from PIL import Image, ImageDraw, ImageFont
import os

def create_default_logo():
    """إنشاء لوجو افتراضي للاختبار"""
    # إنشاء صورة شفافة
    width, height = 200, 80
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # رسم خلفية شبه شفافة
    draw.rectangle([10, 10, width-10, height-10], fill=(0, 0, 0, 180), outline=(255, 255, 255, 255), width=2)
    
    # إضافة نص
    try:
        # محاولة استخدام خط افتراضي
        font = ImageFont.load_default()
    except:
        font = None
    
    text = "AZURA WORLD"
    
    # حساب موضع النص في المنتصف
    if font:
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    else:
        text_width = len(text) * 6  # تقدير تقريبي
        text_height = 11
    
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    # رسم النص
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
    
    # حفظ الصورة
    logo_path = os.path.join('assets', 'logo.png')
    img.save(logo_path, 'PNG')
    print(f"تم إنشاء اللوجو الافتراضي في: {logo_path}")

if __name__ == "__main__":
    create_default_logo()

