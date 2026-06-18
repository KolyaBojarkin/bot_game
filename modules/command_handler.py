from aiogram.filters import Command
from aiogram.types import Message

from .bot_config import admin_ids, dispatcher, users_state
from .buttons import code_button
from .work_json import read


@dispatcher.message(Command("start"))
async def bot_start(message: Message):
    user_id = str(message.from_user.id)
    print(message.from_user.id)
    bot_message = await message.answer("введіть будь ласка код тесту")
    users_state[user_id] = {}
    users_state[user_id]["state"] = "enter_name"
    user_info = users_state[user_id]
    user_info["state"] = "enter_code"
    user_info["message_id"] = bot_message.message_id
    await message.delete()


@dispatcher.message(Command("admin"))
async def admin(message: Message):
    user_id = message.from_user.id
    if user_id in admin_ids:
        tests = read("tests.json")
    for test_name, questions in tests.items():
        text = f"📘 Тест: {test_name}\n\n"
        for i, question in enumerate(questions, start=1):
            text += (
                f"❓ Питання {i}: {question['text']}\n"
                f"✅ Відповідь: {question['true_answer']}\n"
                f"📋 Варіанти: {', '.join(question['options'])}\n\n"
            )
        await message.answer(
            text=text,
            reply_markup=code_button(test_name),
        )
