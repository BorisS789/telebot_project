import telebot
import sqlite3
from dotenv import load_dotenv
import os
import webbrowser
load_dotenv()
bot = telebot.TeleBot(os.getenv('TOKEN'))

@bot.message_handler(commands=['start'])
def start(message):
    conn = sqlite3.connect('fsad.sql')
    cur = conn.cursor()
    user_id = message.chat.id
    cur.execute(
        f'''CREATE TABLE IF NOT EXISTS dni_{user_id} (id INTEGER PRIMARY KEY AUTOINCREMENT,monday TEXT,tuesday TEXT,wednesday TEXT,thursday TEXT,friday TEXT,saturday TEXT,sunday TEXT)''')
    conn.commit()
    cur.close()
    conn.close()
    bot.send_message(message.chat.id, f'Добрый день {message.from_user.first_name}!')
    menu(message)
@bot.message_handler(commands=['help'])
def help(message):
    webbrowser.open('https://www.youtube.com/watch?v=2Q_ZzBGPdqE&list=RD2Q_ZzBGPdqE&start_radio=1')


def menu(message):
    maaaark = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    maaaark.add(telebot.types.KeyboardButton('Хочу посмотреть расписание на неделю'))
    maaaark.add(telebot.types.KeyboardButton('Хочу добавить план на день'))
    maaaark.add(telebot.types.KeyboardButton('Хочу очистить расписаниие'))
    bot.send_message(message.chat.id,'Жду приказаний 😊', reply_markup=maaaark)
@bot.message_handler(content_types=['text'])
def answer_message(message):
    responce=message.text.strip()
    if responce=='Хочу добавить план на день':
        maaaark = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        maaaark.add(telebot.types.KeyboardButton('Понедельник'))
        maaaark.add(telebot.types.KeyboardButton('Вторник'))
        maaaark.add(telebot.types.KeyboardButton('Среда'))
        maaaark.add(telebot.types.KeyboardButton('Четверг'))
        maaaark.add(telebot.types.KeyboardButton('Пятница'))
        maaaark.add(telebot.types.KeyboardButton('Суббота'))
        maaaark.add(telebot.types.KeyboardButton('Воскресенье'))
        bot.send_message(message.chat.id, 'Выберете День для добавления или редактирования дел', reply_markup=maaaark)
        bot.register_next_step_handler(message, pop)
    if responce=='Хочу посмотреть расписание на неделю':
        svoboda(message)
    if responce=='Хочу очистить расписаниие':
        maaaark = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        maaaark.add(telebot.types.KeyboardButton('Удалить все расписание'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Понедельник'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Вторник'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Среду'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Четверг'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Пятницу'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Субботу'))
        maaaark.add(telebot.types.KeyboardButton('Удалить Воскресенье'))
        bot.send_message(message.chat.id, 'Выберете что хотите удалить', reply_markup=maaaark)
        bot.register_next_step_handler(message, delete)

def delete(message):
    responce = message.text.strip()
    x = message.text.strip().split()[1]

    user_id = message.chat.id
    table_name = f'dni_{user_id}'
    criki = {'Понедельник': 'monday', 'Вторник': 'tuesday', 'Среда': 'wednesday', 'Четверг': 'thursday',
             'Пятница': 'friday', 'Суббота': 'saturday', 'Воскресенье': 'sunday'}
    c=criki.get(x)

    if responce=='Удалить все расписание':
        for i in criki.values():
            conn = sqlite3.connect('fsad.sql')
            cur = conn.cursor()
            cur.execute(f"UPDATE {table_name} SET {i} = ? WHERE id = 1", (None,))
            conn.commit()
            cur.close()
            conn.close()
        svoboda(message)
        menu(message)
    else:

        conn = sqlite3.connect('fsad.sql')
        cur = conn.cursor()
        cur.execute(f"UPDATE {table_name} SET {c} = ? WHERE id = 1", (None,))
        conn.commit()
        cur.close()
        conn.close()
        svoboda(message)
        menu(message)

def pop(message):
    selected_day = message.text.strip()
    bot.send_message(message.chat.id, f'Напишите дело для {selected_day}')
    bot.register_next_step_handler(message, lambda msg: update(selected_day, msg))
def update(message, msg2):
    criki = {'Понедельник': 'monday','Вторник': 'tuesday', 'Среда': 'wednesday','Четверг': 'thursday','Пятница': 'friday','Суббота': 'saturday','Воскресенье': 'sunday'}

    resp = msg2.text.strip()
    katastrofa = criki.get(message)
    conn = sqlite3.connect('fsad.sql')
    cur = conn.cursor()
    user_id = msg2.chat.id
    table_name = f'dni_{user_id}'
    cur.execute(f'''CREATE TABLE IF NOT EXISTS {table_name} (id INTEGER PRIMARY KEY AUTOINCREMENT,monday TEXT,tuesday TEXT,wednesday TEXT,thursday TEXT,friday TEXT,saturday TEXT,sunday TEXT)''')
    cur.execute(f"SELECT {katastrofa} FROM {table_name} WHERE id = 1")
    proverka = cur.fetchone()
    if proverka and proverka[0]:
        novie_plani = proverka[0] + '\n' + resp
    else:
        novie_plani = resp
    cur.execute(f"SELECT * FROM {table_name} WHERE id = 1")
    existing_data = cur.fetchone()
    if existing_data:
        cur.execute(f"UPDATE {table_name} SET {katastrofa} = ? WHERE id = 1", (novie_plani,))
    else:
        cur.execute(f"INSERT INTO {table_name} (id, {katastrofa}) VALUES (1, ?)", (novie_plani,))

    conn.commit()
    maaaark = telebot.types.InlineKeyboardMarkup()
    maaaark.add(telebot.types.InlineKeyboardButton('Посмотреть расписание', callback_data='Timetable'))
    bot.send_message(msg2.chat.id, 'Готово', reply_markup=maaaark)
    menu(msg2)






@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    conn = sqlite3.connect('fsad.sql')
    cur = conn.cursor()
    user_id = call.message.chat.id
    table_name = f'dni_{user_id}'
    cur.execute(f'SELECT * FROM {table_name}')
    dni = cur.fetchone()
    info=''

    info += f'Понедельник: {dni[1] or 'Нет планов'}\nВторник: {dni[2]  or'Нет планов'}\nСреда: {dni[3]  or'Нет планов'}\nЧетверг: {dni[4]  or 'Нет планов'}\nПятница: {dni[5]  or 'Нет планов'}\nСуббота: {dni[6]  or 'Нет планов'}\nВоскресенье: {dni[7]  or 'Нет планов'}\n'

    cur.close()
    conn.close()

    bot.send_message(call.message.chat.id, info)
def svoboda(message):
    conn = sqlite3.connect('fsad.sql')
    cur = conn.cursor()
    user_id = message.chat.id
    table_name = f'dni_{user_id}'
    cur.execute(f'SELECT * FROM {table_name}')
    dni = cur.fetchone()
    info=''
    if dni:
        info += f'Понедельник: {dni[1] or 'Нет планов'}\nВторник: {dni[2]  or'Нет планов'}\nСреда: {dni[3]  or'Нет планов'}\nЧетверг: {dni[4]  or 'Нет планов'}\nПятница: {dni[5]  or 'Нет планов'}\nСуббота: {dni[6]  or 'Нет планов'}\nВоскресенье: {dni[7]  or 'Нет планов'}\n'
        cur.close()
        conn.close()
    else:
        info += f'Понедельник: {dni[1] or 'Нет планов'}\nВторник: {dni[2] or 'Нет планов'}\nСреда: {dni[3] or 'Нет планов'}\nЧетверг: {dni[4] or 'Нет планов'}\nПятница: {dni[5] or 'Нет планов'}\nСуббота: {dni[6] or 'Нет планов'}\nВоскресенье: {dni[7] or 'Нет планов'}\n'
        cur.close()
        conn.close()


    bot.send_message(message.chat.id, info)


bot.polling(non_stop=True)