from database import get_setting,set_setting
async def auto_enabled(): return (await get_setting('auto_enabled','1'))=='1'
async def set_auto(value): await set_setting('auto_enabled','1' if value else '0')
