# bot_aiogram_fixed.py — КОПІЮЙ ЦЕ ПОВНІСТЮ
import asyncio
import logging
import aiohttp
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# ==============================
# Налаштування
# ==============================
BOT_TOKEN = ""
WEATHER_KEY = ""
HOROSCOPE_BASE = "http://127.0.0.1:5000/api/v1/get-horoscope"

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
logging.basicConfig(level=logging.INFO)

# Кеш курсів
RATES_CACHE = {}
RATES_TIME = None

# ==============================
# Клавіатури
# ==============================
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🌦 Погода"), KeyboardButton(text="💱 Конвертація валют")],
        [KeyboardButton(text="📉 Курси валют"), KeyboardButton(text="🔮 Гороскоп")],
        [KeyboardButton(text="📦 Замовлення товарів")]
    ],
    resize_keyboard=True
)

# ==============================
# Стани
# ==============================
class Form(StatesGroup):
    waiting_city = State()
    waiting_convert = State()

# ==============================
# Курси валют
# ==============================
async def get_rates():
    global RATES_CACHE, RATES_TIME
    if RATES_TIME and datetime.now() - RATES_TIME < timedelta(hours=24) and RATES_CACHE:
        return RATES_CACHE
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get("https://api.privatbank.ua/p24api/pubinfo?json&exchange&coursid=5", timeout=5) as resp:
                data = await resp.json()
                rates = {"UAH": {"buy": 1.0, "sale": 1.0}}
                for item in data:
                    if item["ccy"] in ["USD", "EUR"]:
                        rates[item["ccy"]] = {"buy": float(item["buy"]), "sale": float(item["sale"])}
                RATES_CACHE = rates
                RATES_TIME = datetime.now()
                return rates
        except:
            return RATES_CACHE or {"USD": {"buy": 41.0, "sale": 42.0}, "EUR": {"buy": 45.0, "sale": 46.0}, "UAH": {"buy": 1, "sale": 1}}

# ==============================
# Гороскоп
# ==============================
async def get_horoscope(sign: str, period: str):
    url = f"{HOROSCOPE_BASE}/{period}"
    params = {"sign": sign}
    if period == "daily":
        params["day"] = "TODAY"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, params=params, timeout=4) as resp:
                if resp.status != 200:
                    return "Сервер гороскопів не відповідає."
                data = await resp.json()
                if not data.get("success"):
                    return "Помилка сервера."
                h = data.get("data", "Гороскоп тимчасово недоступний")
                return f"Гороскоп для {sign.capitalize()}:\n\n{h}"
        except asyncio.TimeoutError:
            return "Таймаут запиту до сервера гороскопів"
        except:
            return "Не вдалося отримати гороскоп"

# ==============================
# Хендлери
# ==============================
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    text = ("Привіт! Дякуємо, що обрали наш бот! 🤖\n\n"
            "Я можу допомогти з:\n"
            "🌦 Погода - введи місто\n"
            "💱 Конвертація валют - обміняй гроші\n"
            "📉 Курси валют - актуальні курси\n"
            "🔮 Гороскоп - щоденний, тижневий або місячний\n"
            "📦 Замовлення товарів - переглянь асортимент\n\n"
            "Використовуй кнопки нижче або команди:\n"
            "/weather, /convert, /rates, /horoscope, /order, /help")
    await message.answer(text, reply_markup=main_kb)

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    text = ("Допомога:\n\n"
            "Я можу допомогти з:\n"
            "🌦 /weather - погода в місті\n"
            "💱 /convert - конвертація валют\n"
            "📉 /rates - курси валют\n"
            "🔮 /horoscope - гороскоп\n"
            "📦 /order - замовлення товарів\n\n"
            "Або використовуй кнопки на клавіатурі!")
    await message.answer(text)

@dp.message(Command("weather"))
async def cmd_weather(message: types.Message, state: FSMContext):
    await weather_start(message, state)

@dp.message(Command("convert"))
async def cmd_convert(message: types.Message, state: FSMContext):
    await convert_start(message, state)

@dp.message(Command("rates"))
async def cmd_rates(message: types.Message):
    await rates_cmd(message)

@dp.message(Command("horoscope"))
async def cmd_horoscope(message: types.Message):
    await horoscope_start(message)

@dp.message(Command("order"))
async def cmd_order(message: types.Message):
    await order_start(message)

@dp.message(F.text == "🌦 Погода")
async def weather_start(message: types.Message, state: FSMContext):
    await state.set_state(Form.waiting_city)
    await message.answer("Введи місто:")

@dp.message(Form.waiting_city)
async def weather_process(message: types.Message, state: FSMContext):
    city = message.text.strip()
    async with aiohttp.ClientSession() as session:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_KEY}&units=metric&lang=ua"
        try:
            async with session.get(url, timeout=5) as resp:
                if resp.status != 200:
                    await message.answer("Місто не знайдено!")
                else:
                    data = await resp.json()
                    text = (f"Погода в {city.capitalize()}:\n"
                            f"Температура: {data['main']['temp']}°C\n"
                            f"Опис: {data['weather'][0]['description'].capitalize()}\n"
                            f"Вітер: {data['wind']['speed']} м/с")
                    await message.answer(text)
        except:
            await message.answer("Помилка запиту погоди")
    await state.clear()

@dp.message(F.text == "📉 Курси валют")
async def rates_cmd(message: types.Message):
    rates = await get_rates()
    text = "Курси ПриватБанк:\n\n"
    for c in ["USD", "EUR"]:
        r = rates[c]
        text += f"{c} → UAH: купівля {r['buy']} | продаж {r['sale']}\n"
    await message.answer(text)

@dp.message(F.text == "💱 Конвертація валют")
async def convert_start(message: types.Message, state: FSMContext):
    await state.set_state(Form.waiting_convert)
    await message.answer("Введи: сума ЗВІДКИ КУДИ\nНаприклад: 100 USD UAH")

@dp.message(Form.waiting_convert)
async def convert_process(message: types.Message, state: FSMContext):
    try:
        parts = message.text.upper().split()
        amount = float(parts[0])
        from_c, to_c = parts[1], parts[2]
        rates = await get_rates()
        if from_c not in rates or to_c not in rates:
            await message.answer("Тільки USD, EUR, UAH")
            return
        uah = amount if from_c == "UAH" else amount * rates[from_c]["buy"]
        result = uah if to_c == "UAH" else uah / rates[to_c]["sale"]
        await message.answer(f"{amount} {from_c} = {result:.2f} {to_c}")
    except:
        await message.answer("Неправильно! Приклад: 100 USD EUR")
    await state.clear()

@dp.message(F.text == "🔮 Гороскоп")
async def horoscope_start(message: types.Message):
    signs = ["aries","taurus","gemini","cancer","leo","virgo","libra","scorpio","sagittarius","capricorn","aquarius","pisces"]
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=s.capitalize(), callback_data=f"sign_{s}") for s in signs[i:i+3]]
            for i in range(0, len(signs), 3)
        ]
    )
    await message.answer("Обери свій знак зодіаку:", reply_markup=kb)

@dp.callback_query(F.data.startswith("sign_"))
async def horoscope_period(call: types.CallbackQuery):
    sign = call.data.split("_")[1]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌞 Сьогодні", callback_data=f"h_daily_{sign}")],
        [InlineKeyboardButton(text="📅 Тиждень",   callback_data=f"h_weekly_{sign}")],
        [InlineKeyboardButton(text="🌙 Місяць",    callback_data=f"h_monthly_{sign}")],
    ])
    await call.message.edit_text("Обери період:", reply_markup=kb)
    await call.answer()

@dp.callback_query(F.data.startswith("h_"))
async def horoscope_show(call: types.CallbackQuery):
    _, period, sign = call.data.split("_", 2)
    mapping = {"daily": "daily", "weekly": "weekly", "monthly": "monthly"}
    await call.message.edit_text("Шукаю гороскоп...")
    text = await get_horoscope(sign, mapping[period])
    await call.message.edit_text(text)
    await call.answer()

@dp.message(F.text == "📦 Замовлення товарів")
async def order_start(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👕 Одяг", callback_data="item_clothes")],
        [InlineKeyboardButton(text="👟 Взуття", callback_data="item_shoes")],
    ])
    await message.answer("Обери категорію:", reply_markup=kb)

@dp.callback_query(F.data.startswith("item_"))
async def show_items(call: types.CallbackQuery):
    items = {
        "clothes": "Куртка – 1200 грн\nПальто – 2500 грн\nСветр – 700 грн",
        "shoes":   "Кросівки – 1500 грн\nЧеревики – 2000 грн"
    }
    key = call.data.split("_")[1]
    await call.message.edit_text(items.get(key, "Немає товарів"))
    await call.answer()

# ==============================
# Запуск
# ==============================
async def main():
    print("Бот на aiogram запущений! Кнопки тепер літають!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())