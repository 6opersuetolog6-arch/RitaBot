from pathlib import Path
import random
from aiogram.types import FSInputFile
from database import use_photo

CAT_DIR = Path(__file__).parent / "assets" / "cats"

async def cat_photo():
    """Return a never-repeated local cat image. No external API or internet required."""
    files = sorted(CAT_DIR.glob("*.jpg"))
    random.shuffle(files)
    for path in files:
        if await use_photo(str(path.resolve())):
            return FSInputFile(path)
    # Reset the photo cycle only after every bundled image has been used.
    import aiosqlite
    from config import config
    async with aiosqlite.connect(config.database_path) as db:
        await db.execute("DELETE FROM photos")
        await db.commit()
    if files:
        path = random.choice(files)
        await use_photo(str(path.resolve()))
        return FSInputFile(path)
    return None
