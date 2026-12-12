import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
@dataclass(frozen=True)
class Config:
    bot_token: str=os.getenv('BOT_TOKEN','')
    owner_id: int=int(os.getenv('OWNER_ID','0') or 0)
    recipient_id: int=int(os.getenv('RECIPIENT_ID','0') or 0)
    timezone: str=os.getenv('TIMEZONE','Europe/Moscow')
    start_hour: int=int(os.getenv('START_HOUR','9'))
    end_hour: int=int(os.getenv('END_HOUR','22'))
    min_messages: int=int(os.getenv('MIN_MESSAGES_PER_DAY','3'))
    max_messages: int=int(os.getenv('MAX_MESSAGES_PER_DAY','7'))
    relationship_start: str=os.getenv('RELATIONSHIP_START','2026-11-13')
    database_path: str=os.getenv('DATABASE_PATH','data/sent_history.db')
    log_level: str=os.getenv('LOG_LEVEL','INFO')

config=Config()
def validate():
    errors=[]
    if not config.bot_token: errors.append('BOT_TOKEN не задан')
    if not config.owner_id or not config.recipient_id: errors.append('OWNER_ID и RECIPIENT_ID должны быть числовыми Telegram ID')
    if config.min_messages<1 or config.max_messages<config.min_messages: errors.append('Некорректный дневной лимит')
    if not 0<=config.start_hour<24 or not 0<=config.end_hour<24 or config.start_hour>=config.end_hour: errors.append('Некорректное окно отправки')
    if errors: raise RuntimeError('; '.join(errors))
    Path(config.database_path).parent.mkdir(parents=True,exist_ok=True)
