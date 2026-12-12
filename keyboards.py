from aiogram.types import ReplyKeyboardMarkup,KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder
MAIN=['❤️ Хочу ещё нежности','🐱 Покажи котика','💌 Скажи что-нибудь милое','🥰 Почему я тебя люблю?','💕 Напомни, как я тебе дорога','🌸 Моё настроение','✨ Удиви меня','💗 Баночка нежности','💌 100 причин моей любви','📸 Наши моменты','🌷 Календарь отношений']
def main_keyboard():
 b=ReplyKeyboardBuilder()
 for x in MAIN: b.add(KeyboardButton(text=x))
 b.adjust(2,2,2,2,2,1); return b.as_markup(resize_keyboard=True)
def mood_keyboard():
 b=ReplyKeyboardBuilder()
 for x in ['🥺 Мне грустно','🥰 Я счастлива','😴 Хочу спать','❤️ Хочу нежности','😡 У меня плохой день','⬅️ Назад']: b.add(KeyboardButton(text=x))
 b.adjust(2,2,2); return b.as_markup(resize_keyboard=True)
