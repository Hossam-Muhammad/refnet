import asyncio, random, re
from pathlib import Path

from telethon import TelegramClient, errors
from telethon.sessions import StringSession

import db, referee
from config import API_ID, API_HASH, CODE_WAIT

CODE = re.compile(r"(?:login code|code)[^0-9]{0,15}(\d{4,6})", re.I)
SESS = Path("sessions")


async def wait_code(prov, phone, base):
    for _ in range(CODE_WAIT // 5):
        await asyncio.sleep(5)
        now = prov.lines(phone)
        for line in now[: max(0, len(now) - base)]:
            m = CODE.search(line)
            if m:
                return m.group(1)
    return None


async def process(phone, prov, sem):
    async with sem:
        phone = "+" + phone
        try:
            base = len(prov.lines(phone.lstrip("+")))
        except Exception:
            base = 0

        c = TelegramClient(StringSession(), API_ID, API_HASH,
                           device_model="Samsung SM-A546B", system_version="13")
        try:
            await c.connect()
            await c.send_code_request(phone)
            code = await wait_code(prov, phone.lstrip("+"), base)
            if not code:
                db.mark(phone.lstrip("+"), "no_code")
                db.bump(prov.name, False)
                return "no_code"

            first, last, _ = referee.profile.person()
            try:
                await c.sign_up(code=code, first_name=first, last_name=last)
            except errors.PhoneNumberOccupiedError:
                try:
                    await c.sign_in(phone=phone, code=code)
                except errors.SessionPasswordNeededError:
                    db.mark(phone.lstrip("+"), "2fa")
                    return "2fa"
            except (errors.PhoneCodeInvalidError, errors.PhoneCodeExpiredError):
                db.mark(phone.lstrip("+"), "bad_code")
                db.bump(prov.name, False)
                return "bad_code"
            except errors.PhoneNumberBannedError:
                db.mark(phone.lstrip("+"), "banned")
                db.bump(prov.name, False)
                return "banned"

            user = await referee.setup(c)
            if not user:
                db.mark(phone.lstrip("+"), "no_username")
                return "no_username"

            state, detail = await referee.refer(c)
            sess = c.session.save()
            (SESS / f"{phone.lstrip('+')}.txt").write_text(sess, encoding="utf-8")
            db.save_account(phone.lstrip("+"), user, sess, state, detail)
            db.mark(phone.lstrip("+"), "ok")
            db.bump(prov.name, state == "credited")
            return state
        except errors.FloodWaitError as e:
            db.mark(phone.lstrip("+"), "flood")
            return f"flood_{e.seconds}"
        except Exception as e:
            db.mark(phone.lstrip("+"), "err")
            return f"err:{str(e)[:70]}"
        finally:
            try:
                await c.disconnect()
            except Exception:
                pass