import logging
from datetime import date
import requests

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message

from config import BOT_TOKEN
from db import init_db, register_user, is_registered, get_balance, set_balance
from flats_db import init_flats_db, insert_test_flats, get_flats_by_budget_usd
from keyboards import main_kb, cancel_kb, zero_balance_kb

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

init_db()
init_flats_db()
insert_test_flats()

waiting_balance_input = set()

PRIVAT_API = "https://api.privatbank.ua/p24api/pubinfo?json&exchange&coursid=5"
rates_cache = {"date": None, "data": None}


def fetch_rates_today(force=False):
    today_str = date.today().isoformat()
    if not force and rates_cache["date"] == today_str and rates_cache["data"]:
        return rates_cache["data"], today_str

    try:
        resp = requests.get(PRIVAT_API, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        rates_cache["date"] = today_str
        rates_cache["data"] = data
        return data, today_str
    except Exception:
        return rates_cache["data"], today_str


def get_usd_sale_rate(rates_data):
    for item in rates_data:
        if item.get("ccy") == "USD":
            return float(item.get("sale"))
    return None


# ============================ КОМАНДИ ============================

@dp.message(F.text == "/start")
async def start(msg: Message):
    user_id = msg.from_user.id

    if not is_registered(user_id):
        await msg.answer("👋 Вітаю! Спочатку зареєструйтесь: /register")
        return

    bal = get_balance(user_id)
    name = msg.from_user.full_name

    if bal == 0:
        await msg.answer(f"👤 {name}\nВаш баланс: 0$\nПоповніть, щоб отримати доступ до функцій.",
                         reply_markup=zero_balance_kb())
    else:
        await msg.answer(f"👤 {name}\nВаш баланс: {bal}$",
                         reply_markup=main_kb(bal))


@dp.message(F.text == "/register")
async def register_cmd(msg: Message):
    user_id = msg.from_user.id
    name = msg.from_user.full_name

    if is_registered(user_id):
        bal = get_balance(user_id)
        if bal == 0:
            await msg.answer(f"👤 {name}\nВи вже зареєстровані. Баланс: 0$",
                             reply_markup=zero_balance_kb())
        else:
            await msg.answer(f"👤 {name}\nВи вже зареєстровані. Баланс: {bal}$",
                             reply_markup=main_kb(bal))
        return

    register_user(user_id, name)
    await msg.answer(f"✔️ Реєстрація успішна!\n👤 {name}\nБаланс: 0$",
                     reply_markup=zero_balance_kb())


@dp.message(F.text == "/balance")
async def balance_cmd(msg: Message):
    user_id = msg.from_user.id
    if not is_registered(user_id):
        await msg.answer("❗ Спершу зареєструйтесь: /register")
        return

    bal = get_balance(user_id)
    name = msg.from_user.full_name

    if bal == 0:
        await msg.answer(f"👤 {name}\nВаш баланс: 0$", reply_markup=zero_balance_kb())
    else:
        await msg.answer(f"👤 {name}\nВаш баланс: {bal}$", reply_markup=main_kb(bal))


@dp.message(F.text == "/topup")
async def topup_cmd(msg: Message):
    if not is_registered(msg.from_user.id):
        await msg.answer("❗ Спершу зареєструйтесь: /register")
        return

    waiting_balance_input.add(msg.from_user.id)
    await msg.answer("Введіть суму у $:", reply_markup=cancel_kb())


# ============================ КНОПКИ ============================

@dp.message(F.text == "❌ Скасувати")
async def cancel_balance(msg: Message):
    waiting_balance_input.discard(msg.from_user.id)
    bal = get_balance(msg.from_user.id)

    if bal == 0:
        await msg.answer("Скасовано.", reply_markup=zero_balance_kb())
    else:
        await msg.answer("Скасовано.", reply_markup=main_kb(bal))


@dp.message(F.text == "💰 Встановити баланс")
@dp.message(F.text.regexp(r"💰 Змінити баланс.*"))
async def change_balance(msg: Message):
    waiting_balance_input.add(msg.from_user.id)
    await msg.answer("Введіть новий бюджет у $:", reply_markup=cancel_kb())


@dp.message(F.text == "💱 Курс валют")
async def currency_cmd(msg: Message):
    if not is_registered(msg.from_user.id):
        await msg.answer("❗ Спершу зареєструйтесь: /register")
        return

    data, dt = fetch_rates_today()
    if not data:
        await msg.answer("❌ Курс недоступний, спробуйте пізніше.")
        return

    usd = next((i for i in data if i["ccy"] == "USD"), None)
    eur = next((i for i in data if i["ccy"] == "EUR"), None)

    text = f"📅 Курс на {dt}\n\n"
    text += f"USD: buy {usd['buy']} | sale {usd['sale']}\n"
    text += f"EUR: buy {eur['buy']} | sale {eur['sale']}"

    bal = get_balance(msg.from_user.id)

    if bal == 0:
        await msg.answer(text, reply_markup=zero_balance_kb())
    else:
        await msg.answer(text, reply_markup=main_kb(bal))


# ============================ ДІЇ ============================

@dp.message()
async def handle_any(msg: Message):
    user_id = msg.from_user.id
    text = msg.text.strip()

    if not is_registered(user_id):
        await msg.answer("❗ Спершу зареєструйтесь: /register")
        return

    # очікуємо ввод бюджету
    if user_id in waiting_balance_input:
        if not text.isdigit():
            waiting_balance_input.discard(user_id)
            bal = get_balance(user_id)
            kb = zero_balance_kb() if bal == 0 else main_kb(bal)
            await msg.answer("❌ Невірний формат.", reply_markup=kb)
            return

        amount = int(text)
        set_balance(user_id, amount)
        waiting_balance_input.discard(user_id)

        if amount == 0:
            await msg.answer("Баланс встановлено: 0$", reply_markup=zero_balance_kb())
        else:
            await msg.answer(f"✔️ Баланс оновлено: {amount}$", reply_markup=main_kb(amount))
        return

    # підбір житла
    if text == "🏠 Підібрати житло":
        bal = get_balance(user_id)

        if bal == 0:
            await msg.answer("❗ Поповніть баланс, щоб підібрати житло.", reply_markup=zero_balance_kb())
            return

        rates, dt = fetch_rates_today()
        usd_rate = get_usd_sale_rate(rates)
        flats = get_flats_by_budget_usd(bal, usd_rate)

        if not flats:
            await msg.answer("Нічого не знайдено.", reply_markup=main_kb(bal))
            return

        lines = []
        for name, price_usd in flats:
            uah = int(price_usd * usd_rate)
            lines.append(f"{name} — {price_usd}$ (~{uah}₴ по курсу {usd_rate})")

        await msg.answer("\n".join(lines), reply_markup=main_kb(bal))
        return

    bal = get_balance(user_id)
    if bal == 0:
        await msg.answer("Недоступно. Поповніть баланс.", reply_markup=zero_balance_kb())
    else:
        await msg.answer("Не зрозумів команду.", reply_markup=main_kb(bal))


if __name__ == "__main__":
    dp.run_polling(bot)
