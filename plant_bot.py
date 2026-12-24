
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.session.aiohttp import AiohttpSession  # <-- добавить

# ВСТАВЬТЕ СВОЙ ТОКЕН ОТ @BotFather
TOKEN = "9217643702:AAEqASM3fxrZeTOQlc_pQclP3NNnElMFWuY"

proxy_url = "MTPROTO://127.0.0.1:1443"   # <-- замените порт на ваш
session = AiohttpSession(proxy=server=127.0.0.1&port=1443)  # <-- добавить
bot = Bot(token=TOKEN, session=session)    # <-- добавить session
dp = Dispatcher()



user_frequency = {}


WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я помогу составить календарь полива растений 🌱\n\n"
        "Напиши, как часто нужно поливать растение (в днях). Например: `3` или `7`.\n"
        "Также можно указать дату первого полива в формате `ДД.ММ.ГГГГ` через пробел. "
        "Например: `3 01.01.2025`.\n"
        "Если дату не указывать, начну с сегодняшнего дня."
    )

@dp.message()
async def handle_frequency(message: types.Message):
    text = message.text.strip()
    
    parts = text.split()
    if not parts or not parts[0].isdigit():
        await message.answer("Пожалуйста, введите число — частоту полива в днях (например, 3).")
        return
    
    frequency = int(parts[0])
    if frequency <= 0 or frequency > 30:
        await message.answer("Введите число от 1 до 30.")
        return

    
    start_date = date.today()
    if len(parts) > 1:
        try:
            start_date = datetime.strptime(parts[1], "%d.%m.%Y").date()
        except ValueError:
            await message.answer("Неверный формат даты. Используйте ДД.ММ.ГГГГ, например 01.01.2025.")
            return

   
    today = date.today()
    year, month = today.year, today.month
    _, last_day = calendar.monthrange(year, month)

    schedule_dates = []
    current = start_date
    while current.month == month and current.year == year:
        if current.day >= 1:
            schedule_dates.append(current)
        current += timedelta(days=frequency)
    
    
    schedule_dates = [d for d in schedule_dates if d >= today and d.month == month and d.year == year]

    if not schedule_dates:
        # Если в этом месяце нет дат
        next_month = month + 1
        next_year = year
        if next_month > 12:
            next_month = 1
            next_year += 1
        _, last_day_next = calendar.monthrange(next_year, next_month)

        current = start_date
        while current <= date(next_year, next_month, last_day_next):
            if current.month == next_month and current.year == next_year:
                schedule_dates.append(current)
            current += timedelta(days=frequency)

    # Формируем текст плана
    month_name = [
        "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
    ][schedule_dates[0].month - 1 if schedule_dates else month - 1]

    if schedule_dates:
        year_show = schedule_dates[0].year
        month_show = schedule_dates[0].month
    else:
        year_show = year
        month_show = month

    lines = [f"🗓 <b>План полива на {month_name} {year_show}</b>\n"]
    if schedule_dates:
        for d in schedule_dates:
            weekday = WEEKDAYS[d.weekday()]
            lines.append(f"• {d.strftime('%d.%m.%Y')} ({weekday})")
    else:
        lines.append("В этом месяце полив не требуется (или дата начала слишком поздняя).")

    await message.answer("\n".join(lines), parse_mode="HTML")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())