from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def zero_balance_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="💰 Змінити баланс")],
                  [KeyboardButton(text="💱 Курс валют")]],
     
        resize_keyboard=True
    )   

def main_kb(balance):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🏠 Підібрати житло")],
            [KeyboardButton(text=f"💰 Змінити баланс ({balance}$)")],
            [KeyboardButton(text="💱 Курс валют")]
        ],
        resize_keyboard=True
    )


def cancel_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
