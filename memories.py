from database import add_memory, list_memories
import random
async def random_memory():
 rows=await list_memories(); return random.choice(rows) if rows else None
