import asyncio, logging, random, json
from pathlib import Path
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from config import config, validate
from database import init_db, record_sent, opened_reason_numbers, open_reason, list_memories, opened_note_ids, open_note
from keyboards import main_keyboard, mood_keyboard
from admin import router as admin_router
from compliments import get_compliment
from cats import cat_photo
from mood import MOODS
from anniversary import relationship_info

START = '''Привет, Риточка! ❤️

Этот маленький уголок создан специально для тебя.

Здесь тебя всегда будут ждать приятные слова, милые котики, небольшие сюрпризы и напоминания о том, насколько ты особенная.

Иногда я буду появляться здесь совершенно неожиданно, просто чтобы напомнить тебе, как сильно ты мне дорога.

Улыбайся чаще, моя хорошая. Ты заслуживаешь всего самого прекрасного. 🥹❤️'''

async def main():
    validate()
    # Создаём каталог логов до открытия FileHandler. На хостингах каталог
    # /app/logs часто отсутствует при первом запуске контейнера.
    log_dir = Path('logs')
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / 'bot.log'
    logging.basicConfig(
        level=getattr(logging, config.log_level.upper(), logging.INFO),
        format='%(asctime)s %(levelname)s %(name)s: %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(),
        ],
    )
    await init_db()
    bot=Bot(config.bot_token); dp=Dispatcher(); dp.include_router(admin_router)
    def allowed(m): return m.from_user.id in (config.owner_id,config.recipient_id)
    @dp.message(CommandStart())
    async def start(m: Message):
        if m.from_user.id==config.recipient_id: await m.answer(START,reply_markup=main_keyboard())
        elif m.from_user.id==config.owner_id: await m.answer('Бот запущен. Админ-команды: /admin')
    @dp.message(F.text)
    async def actions(m: Message):
        if not allowed(m) or m.from_user.id!=config.recipient_id: return
        t=m.text
        if t=='🌸 Моё настроение': return await m.answer('Как ты себя чувствуешь?',reply_markup=mood_keyboard())
        if t in MOODS:
            await m.answer(MOODS[t],reply_markup=main_keyboard()); await record_sent(m.from_user.id,'mood',MOODS[t],'button')
            if t=='🥺 Мне грустно':
                photo=await cat_photo()
                if photo: await m.answer_photo(photo,caption='Маленький котик для тебя. ❤️')
            return
        if t=='⬅️ Назад': return await m.answer('Я здесь ❤️',reply_markup=main_keyboard())
        if t=='🐱 Покажи котика':
            photo=await cat_photo()
            if photo: await m.answer_photo(photo,caption='Котик специально для тебя. 🐱❤️')
            else: await m.answer('Котики временно спрятались. Но ты всё равно заслуживаешь улыбку. ❤️')
            return
        if t=='🌷 Календарь отношений':
            start,days,months,nxt=relationship_info(config.relationship_start)
            await m.answer(f'❤️ Мы вместе с {start:%d.%m.%Y}\nПрошло дней: {days}\nПолных месяцев: {months}\nСледующая годовщина: {nxt:%d.%m.%Y}'); return
        if t=='📸 Наши моменты':
            rows=await list_memories()
            if not rows: return await m.answer('Наш музей пока ждёт первые воспоминания. ❤️')
            row=random.choice(rows); await m.answer(f'📸 {row[1]} · {row[2]}\n\n{row[3]}'); return
        if t=='💌 100 причин моей любви':
            reasons=json.loads(open('data/reasons.json',encoding='utf-8').read()); opened=await opened_reason_numbers(); available=[r for r in reasons if r['number'] not in opened]
            if not available: return await m.answer('Ты открыла все 100 причин. И это всё равно лишь малая часть. ❤️')
            r=available[0]; await open_reason(r['number']); await m.answer(f'Причина №{r["number"]} ❤️\n{r["text"]}\n\nОткрыто: {len(opened)+1}/100'); return
        if t=='💗 Баночка нежности':
            from pathlib import Path
            notes=json.loads(Path('data/reasons_notes.json').read_text(encoding='utf-8')); opened_notes=await opened_note_ids(); available=[(i,n) for i,n in enumerate(notes,1) if i not in opened_notes]
            if not available: return await m.answer('Баночка пока пуста. Я обязательно добавлю туда новые записки. ❤️')
            i,note=random.choice(available); await open_note(i); await m.answer(note+' ❤️'); return
        if t=='🥰 Почему я тебя люблю?':
            text=await get_compliment(); await m.answer(text); await record_sent(m.from_user.id,'compliment',text,'button'); return
        if t in ('❤️ Хочу ещё нежности','💌 Скажи что-нибудь милое','💕 Напомни, как я тебе дорога','✨ Удиви меня'):
            if t=='💕 Напомни, как я тебе дорога': text='Рита, ты важна для меня не за что-то конкретное. Мне дороги твоя личность, наши разговоры и возможность быть частью твоей жизни. ❤️'
            else: text=await get_compliment()
            if t=='✨ Удиви меня':
                photo=await cat_photo()
                if photo: await m.answer_photo(photo,caption=text); await record_sent(m.from_user.id,'surprise',text,'button'); return
            await m.answer(text); await record_sent(m.from_user.id,'compliment',text,'button'); return
    from scheduler import scheduler, restore_schedule
    scheduler.start(); await restore_schedule(bot)
    await dp.start_polling(bot,allowed_updates=dp.resolve_used_update_types())
if __name__=='__main__': asyncio.run(main())
