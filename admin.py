import json
from pathlib import Path
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from config import config
from database import stats, get_history, add_memory, record_sent, pending_schedule
from compliments import get_compliment
from letters import get_letter
router = Router()
def owner(m): return m.from_user.id == config.owner_id
@router.message(Command('admin'))
async def admin(m: Message):
    if owner(m): await m.answer('Панель владельца:\n/stats /history /send /letter /memory ДАТА | НАЗВАНИЕ | ОПИСАНИЕ /add ТЕКСТ /schedule /restart_schedule /library /test')
@router.message(Command('stats'))
async def stats_cmd(m: Message):
    if not owner(m): return
    s=await stats(); await m.answer(f"Отправлено: {s['sent']}\nАвтоматически: {s['auto']}\nВоспоминаний: {s['memories']}\nОткрыто причин: {s['reasons']}")
@router.message(Command('history'))
async def history_cmd(m: Message):
    if not owner(m): return
    rows=await get_history(15); await m.answer('\n\n'.join(f'[{x[2]}] {x[0]}: {x[1][:220]}' for x in rows) or 'История пока пуста.')
@router.message(Command('send'))
async def send_cmd(m: Message):
    if not owner(m): return
    text=await get_compliment(); await m.bot.send_message(config.recipient_id,text); await record_sent(config.recipient_id,'compliment',text,'manual'); await m.answer('Комплимент отправлен.')
@router.message(Command('letter'))
async def letter_cmd(m: Message):
    if not owner(m): return
    text=await get_letter(); await m.bot.send_message(config.recipient_id,text); await record_sent(config.recipient_id,'letter',text,'manual'); await m.answer('Письмо отправлено.')
@router.message(Command('memory'))
async def memory_cmd(m: Message):
    if not owner(m): return
    raw=m.text.partition(' ')[2].split('|',2)
    if len(raw)<3: return await m.answer('Формат: /memory 2026-11-13 | Название | Описание')
    await add_memory(*(x.strip() for x in raw)); await m.answer('Воспоминание сохранено.')
@router.message(Command('add'))
async def add_cmd(m: Message):
    if not owner(m): return
    text=m.text.partition(' ')[2].strip()
    if not text: return await m.answer('После /add напиши текст комплимента.')
    p=Path('data/compliments.json'); items=json.loads(p.read_text(encoding='utf-8'))
    if any(x['text'].strip().casefold()==text.casefold() for x in items): return await m.answer('Такой текст уже есть в библиотеке.')
    items.append({'category':'Добавлено владельцем','text':text}); p.write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8'); await m.answer('Добавлено в библиотеку.')
@router.message(Command('schedule'))
async def schedule_cmd(m: Message):
    if not owner(m): return
    rows=await pending_schedule(); await m.answer('\n'.join(f'{r[1]} — {r[2]}' for r in rows) or 'Нет ожидающих отправок.')
@router.message(Command('restart_schedule'))
async def restart_cmd(m: Message):
    if not owner(m): return
    from scheduler import plan_day
    await plan_day(m.bot); await m.answer('Расписание пересоздано.')
@router.message(Command('library'))
async def library_cmd(m: Message):
    if not owner(m): return
    from compliments import PARTS, TEMPLATES
    combinations=1
    for values in PARTS.values(): combinations*=len(values)
    combinations*=len(TEMPLATES)
    prepared=len(json.loads(Path('data/compliments.json').read_text(encoding='utf-8')))
    await m.answer(
        f"ИИ полностью удалён.\n"
        f"Локальная библиотека работает без интернета.\n"
        f"Базовых сочетаний: {combinations:,}.\n"
        f"Подготовленных комплиментов: {prepared}"
    )
@router.message(Command('test'))
async def test_cmd(m: Message):
    if not owner(m): return
    from cats import cat_photo
    photo=await cat_photo(); await m.answer('Локальная библиотека котиков доступна.' if photo else 'Фотографии не найдены.')
