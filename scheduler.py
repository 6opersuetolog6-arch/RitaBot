import random
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from config import config
from database import save_schedule,pending_schedule,mark_schedule,count_today,record_sent,was_sent
from compliments import get_compliment
from cats import cat_photo
from letters import get_letter
from anniversary import anniversary_message, months_between
from settings import auto_enabled

scheduler=AsyncIOScheduler(timezone=config.timezone)
async def send_auto(bot, kind='compliment'):
    if not await auto_enabled() or await count_today()>=config.max_messages: return
    text=await get_letter() if kind=='letter' else await get_compliment()
    if await was_sent(text): text=await get_compliment()
    if random.random()<0.28:
        photo=await cat_photo()
        if photo: await bot.send_photo(config.recipient_id,photo,caption=text)
        else: await bot.send_message(config.recipient_id,text)
    else: await bot.send_message(config.recipient_id,text)
    await record_sent(config.recipient_id,kind,text,'auto')
async def plan_day(bot, day=None):
    tz=ZoneInfo(config.timezone); day=day or datetime.now(tz).date()
    n=random.randint(config.min_messages,config.max_messages)
    start=datetime.combine(day,datetime.min.time(),tz).replace(hour=config.start_hour)
    end=datetime.combine(day,datetime.min.time(),tz).replace(hour=config.end_hour)
    seconds=int((end-start).total_seconds()); slots=sorted(random.sample(range(0,seconds),n))
    items=[]
    for i,sec in enumerate(slots):
        dt=start+timedelta(seconds=sec); kind='letter' if i==n-1 and random.random()<0.2 else 'compliment'
        items.append((dt,kind,{}))
    await save_schedule(items)
    for ident,when,kind,payload in await pending_schedule():
        dt=datetime.fromisoformat(when)
        if dt.date()==day:
            scheduler.add_job(_scheduled,'date',run_date=dt,args=[bot,ident,kind],id=f'saved_{ident}',replace_existing=True,misfire_grace_time=3600)
async def _scheduled(bot,ident,kind):
    try: await send_auto(bot,kind); await mark_schedule(ident,'sent')
    except Exception:
        await mark_schedule(ident,'failed')
async def anniversary_check(bot):
    tz=ZoneInfo(config.timezone); today=datetime.now(tz).date(); start=date.fromisoformat(config.relationship_start)
    if today.day!=13 or today<start: return
    months=months_between(start,today)
    if months<1: return
    text=anniversary_message(months)
    if await was_sent(text): return
    photo=await cat_photo()
    if photo: await bot.send_photo(config.recipient_id,photo,caption=text)
    else: await bot.send_message(config.recipient_id,text)
    await record_sent(config.recipient_id,'anniversary',text,'auto')
async def restore_schedule(bot):
    tz=ZoneInfo(config.timezone); now=datetime.now(tz)
    rows=await pending_schedule()
    if not rows: await plan_day(bot,now.date())
    else:
        for ident,when,kind,payload in rows:
            dt=datetime.fromisoformat(when)
            if dt<=now: await mark_schedule(ident,'missed'); continue
            scheduler.add_job(_scheduled,'date',run_date=dt,args=[bot,ident,kind],id=f'saved_{ident}',replace_existing=True,misfire_grace_time=3600)
    scheduler.add_job(plan_day,'cron',hour=0,minute=5,args=[bot],id='daily_plan',replace_existing=True)
    scheduler.add_job(anniversary_check,'cron',hour=9,minute=5,args=[bot],id='anniversary_check',replace_existing=True)
