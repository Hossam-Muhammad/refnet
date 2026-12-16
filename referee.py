import asyncio, random, re

from telethon import errors
from telethon.tl.functions.channels import JoinChannelRequest
from telethon.tl.functions.messages import StartBotRequest
from telethon.tl.functions.account import CheckUsernameRequest, UpdateUsernameRequest
from telethon.tl.functions.photos import UploadProfilePhotoRequest

import profile
from config import REF, BOT, CHANNEL

OK = re.compile(r"0\.20|credited|تم احتساب", re.I)
PEND = re.compile(r"pending|قيد المراجعة|انتظر", re.I)
DUP = re.compile(r"already|مسبق|مسجل قبل", re.I)


async def setup(c):
    first, last, cand = profile.person()
    try:
        await c(UploadProfilePhotoRequest(file=await c.upload_file(profile.avatar(first[0] + last[0]))))
    except Exception:
        pass

    user = ""
    if not (await c.get_me()).username:
        for _ in range(5):
            try:
                if await c(CheckUsernameRequest(cand)):
                    await c(UpdateUsernameRequest(cand))
                    user = cand
                    break
            except errors.UsernameOccupiedError:
                cand = f"{cand}{random.randint(1, 99)}"
    else:
        user = (await c.get_me()).username
    return user


async def refer(c):
    try:
        await c(JoinChannelRequest(CHANNEL))
    except errors.UserAlreadyParticipantError:
        pass
    await asyncio.sleep(random.uniform(4, 9))

    bot = await c.get_entity(BOT)
    await c(StartBotRequest(bot=bot, peer=bot, start_param=REF))
    await asyncio.sleep(random.uniform(7, 12))

    msgs = await c.get_messages(bot, limit=3)
    txt = " ".join(m.message or "" for m in msgs)
    if OK.search(txt):
        return "credited", txt[:120]
    if DUP.search(txt):
        return "duplicate", txt[:120]
    if PEND.search(txt):
        return "pending", txt[:120]
    return "unknown", txt[:120]