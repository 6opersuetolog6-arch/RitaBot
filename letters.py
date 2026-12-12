import json, random
from pathlib import Path
from database import was_sent
async def get_letter():
 items=json.loads(Path('data/letters.json').read_text(encoding='utf-8'))
 for item in random.sample(items,len(items)):
  if not await was_sent(item['text']): return item['text']
 return 'Рита, спасибо за то, что ты есть в моей жизни. Я очень ценю наши отношения и хочу бережно создавать с тобой новые воспоминания. ❤️'
