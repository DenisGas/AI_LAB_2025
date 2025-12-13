import tensorflow as tf
from fastapi import FastAPI
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import numpy as np
import matplotlib.pyplot as plt
import os
import json
import datetime

app = FastAPI()

model = tf.keras.models.load_model('cifar_model.keras')

class_names = ['Літак', 'Автомобіль', 'Птах', 'Кіт', 'Олень', 'Собака', 'Жаба', 'Кінь', 'Корабель', 'Вантажівка']

os.makedirs('result/solo', exist_ok=True)
os.makedirs('result/combo', exist_ok=True)

LOG_FILE = 'results_log.json'

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_log(entry):
    log = load_log()
    log.append(entry)
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

# Завантаження дизайну для combo
def load_design():
    default = {
        "canvas_width": 900,
        "canvas_height": 600,
        "margin": 40,
        "photo_size": 240,
        "font_title_size": 32,
        "font_best_size": 50,
        "font_alt_size": 30,
        "font_link_size": 24,
        "bg_color": [255, 255, 255],
        "text_color": "black",
        "best_color": "green",
        "alt_color": "red",
        "link_color": "blue"
    }
    try:
        with open('design.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
            return {**default, **config}
    except:
        return default

@app.get("/classify")
def classify(url: str, save: bool = True):
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
    except:
        return {"error": "Не вдалося завантажити фото"}

    original_img = Image.open(BytesIO(resp.content)).convert('RGB')

    # Квадратний оригінал для combo
    width, height = original_img.size
    size = min(width, height)
    left = (width - size) // 2
    top = (height - size) // 2
    original_square = original_img.crop((left, top, left + size, top + size))

    # Оброблене
    processed_small = original_img.resize((32, 32))
    img_array = np.array(processed_small).reshape(1, 32, 32, 3) / 255.0

    pred = model.predict(img_array)[0]
    top_indices = np.argsort(pred)[-4:][::-1]
    best_cls = top_indices[0]
    best_conf = pred[best_cls] * 100

    result = {
        'original_url': url,
        'best_class': class_names[best_cls],
        'best_confidence': f'{best_conf:.2f}%',
        'top_alternatives': [
            {'class': class_names[i], 'confidence': f'{pred[i]*100:.2f}%'} for i in top_indices[1:]
        ],
        'saved_files': []
    }

    # Якщо save=true — зберігаємо і solo, і combo
    if save:
        # SOLO — просте фото
        plt.figure(figsize=(6,6))
        plt.imshow(processed_small)
        plt.title(f"{class_names[best_cls]} ({best_conf:.2f}%)", fontsize=20, color='green')
        plt.axis('off')
        solo_file = f"result/solo/solo_{os.urandom(4).hex()}.png"
        plt.savefig(solo_file, bbox_inches='tight')
        plt.close()
        result['saved_files'].append(solo_file)


        s = load_design()

        canvas = Image.new('RGB', (s['canvas_width'], s['canvas_height']), tuple(s['bg_color']))

        orig_resized = original_square.resize((s['photo_size'], s['photo_size']))
        canvas.paste(orig_resized, (s['margin'], s['margin']))

        processed_large = processed_small.resize((s['photo_size'], s['photo_size']))
        canvas.paste(processed_large, (s['canvas_width'] - s['photo_size'] - s['margin'], s['margin']))

        draw = ImageDraw.Draw(canvas)

        try:
            font_title = ImageFont.truetype("arial.ttf", s['font_title_size'])
            font_best = ImageFont.truetype("arial.ttf", s['font_best_size'])
            font_alt = ImageFont.truetype("arial.ttf", s['font_alt_size'])
            font_link = ImageFont.truetype("arial.ttf", s['font_link_size'])
        except:
            font_title = ImageFont.load_default()
            font_best = font_title
            font_alt = font_title
            font_link = font_title

        draw.text((s['margin'] + 20, 10), "Оригінал", fill=s['text_color'], font=font_title)
        draw.text((s['canvas_width'] - s['photo_size'] - s['margin'] + 20, 10), "Оброблене зображення", fill=s['text_color'], font=font_title)

        y_center = s['margin'] + s['photo_size'] + 20
        draw.text((s['canvas_width'] // 2 - 150, y_center), f"{class_names[best_cls]} — {best_conf:.2f}%", fill=s['best_color'], font=font_best)

        y_alt = y_center + 60
        # draw.text((s['canvas_width'] // 2 - 75, y_alt), "Топ альтернативи:", fill=s['text_color'], font=font_alt)
        # y_alt += 30
        x_start = s['canvas_width'] // 2 - 250
        for i, alt in enumerate(result['top_alternatives']):
            draw.text((x_start + 180 - 75, y_alt), f"{alt['class']} — {alt['confidence']}", fill=s['alt_color'], font=font_alt)
            y_alt += 30

        y_link = s['canvas_height'] - 60
        link_text = "Оригінал фото:"
        draw.text((s['margin'], y_link), link_text, fill=s['text_color'], font=font_link)
        draw.text((s['margin'] + draw.textlength(link_text, font_link) + 10, y_link), url, fill=s['link_color'], font=font_link)

        combo_file = f"result/combo/combo_{os.urandom(4).hex()}.png"
        canvas.save(combo_file)
        result['saved_files'].append(combo_file)

    # Лог результатів
    log_entry = {
        'timestamp': datetime.datetime.now().isoformat(),
        'url': url,
        'best_class': class_names[best_cls],
        'confidence': f'{best_conf:.2f}%',
        'saved_files': result['saved_files']
    }
    save_log(log_entry)

    result['log_note'] = f"Запис додано в {LOG_FILE}"

    return result