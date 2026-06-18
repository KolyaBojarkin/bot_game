import random

from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
)

from .bot_config import admin_ids, bot, dispatcher, users_state
from .buttons import end_test, next_question, test_options, test_start_button
from .work_json import read, write


def build_status_text(users:dict, question_number:int, target_count:int):
    users_list = []
    for user in users.values():
        if len(user["answers"]) >= target_count:
            users_list.append(f"✅ {user["name"]}")
        else: 
            users_list.append(f"⌛️ {user["name"]}")
    return f"Питання {question_number}:\n" + "\n".join(users_list)

@dispatcher.callback_query()
async def test(callback: CallbackQuery):
    # split - метод, который разделяет строку на список
    callback_data = callback.data.split("/")
    action = callback_data[0]

    if action == "get_code":
        data = read("tests.json")
        active_data = read("active_tests.json")
        random_num = random.randint(100000, 999999)
        test_data = {"test": data[callback_data[1]], "users": {}}
        active_data[str(random_num)] = test_data
        write(data=active_data, json_name="active_tests.json")
        await callback.message.edit_text(
            str(random_num), reply_markup=test_start_button(code=random_num)
        )

    if action == "start":
        data = read("active_tests.json")
        current_test = data[callback_data[1]]
        questions = current_test["test"]
        first_question = questions[0]
        users: dict = current_test["users"]
        for user_id in users:
            user_info = users_state[user_id]
            await bot.edit_message_text(
                chat_id=user_id,
                message_id=user_info["message_id"],
                text=first_question["text"],
                reply_markup=test_options(
                    first_question["options"],
                    callback_data[1],
                    first_question["true_answer"],
                ),
            )
        if "admin_message_id" in current_test:
            await bot.edit_message_text(
                text=build_status_text(users=users, question_number=1, target_count=1),
                chat_id=admin_ids[0],
                message_id=current_test["admin_message_id"],
            )
        await callback.message.edit_text(
            text=first_question["text"],
            reply_markup=next_question(0, callback_data[1]),
        )
    if action == "next_question":
        data = read("active_tests.json")
        current_test = data[callback_data[2]]
        questions = current_test["test"]
        current_question = questions[int(callback_data[1])]
        users: dict = current_test["users"]
        for user_id in users.keys():
            user_info = users_state[user_id]
            bot_message = await bot.edit_message_text(
                chat_id=int(user_id),
                message_id=user_info["message_id"],
                text=current_question["text"],
                reply_markup=test_options(
                    current_question["options"],
                    callback_data[2],
                    current_question["true_answer"],
                ),
            )
            user_info["message_id"] = bot_message.message_id
            if "last_answer" in user_info:
                try:
                    await bot.delete_message(
                        chat_id=int(user_id),
                        message_id=user_info["last_answer"],
                    )
                except Exception as e:
                    print("Ошибка удаления:", e)
        if "admin_message_id" in current_test:
            await bot.edit_message_text(
                text=build_status_text(users=users, question_number= int(callback_data[1])+1, target_count= int(callback_data[1])+1),
                chat_id=admin_ids[0],
                message_id=current_test["admin_message_id"],
            )
        if int(callback_data[1]) == len(questions) - 1:
            await callback.message.edit_text(
                text=current_question["text"],
                reply_markup=end_test(callback_data[2]),
            )
        else:
            await callback.message.edit_text(
                text=current_question["text"],
                reply_markup=next_question(callback_data[1], callback_data[2]),
            )
        
    if action == "answer":
        data = read("active_tests.json")
        current_test = data[callback_data[2]]
        users = current_test["users"]
        user = users[str(callback.from_user.id)]
        user_info = users_state[str(callback.from_user.id)]
        if callback_data[3] == "1":
            user["answers"].append(1)
            bot_message = await bot.send_message(
                chat_id=callback.from_user.id,
                text="ви відповіли правильно ✅ ",
            )
            await callback.message.edit_text(
                text=callback.message.text,
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[]),
            )
            user_info["last_answer"] = bot_message.message_id
        else:
            user["answers"].append(0)
            bot_message = await bot.send_message(
                chat_id=callback.from_user.id,
                text="ви відповіли не правильно 🚫",
            )
            await callback.message.edit_text(
                text=callback.message.text,
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[]),
            )
            user_info["last_answer"] = bot_message.message_id

        if "admin_message_id" in current_test:
            await bot.edit_message_text(
                text=build_status_text(users=users, question_number= len(user["answers"]), target_count= len(user["answers"])),
                chat_id=admin_ids[0],
                message_id=current_test["admin_message_id"],
            )    
        else:
            admin_message = await bot.send_message(
                text=build_status_text(users=users, question_number= len(user["answers"]), target_count= len(user["answers"])),
                chat_id=admin_ids[0],
            )
            current_test["admin_message_id"] = admin_message.message_id
        write(data, "active_tests.json")
        
    if action == "end_test":
        data = read("active_tests.json")
        current_test = data[callback_data[1]]
        users = current_test["users"]
        results: list | None = []
        for user_id, user_value in users.items():
            user_info = users_state[user_id]
            questions_len = len(user_value["answers"])
            user_score = 0
            for score in user_value["answers"]:
                user_score += int(score)
            await bot.edit_message_text(
                chat_id=int(user_id),
                message_id=user_info["message_id"],
                text=f"Ваш результат - {user_score}/{questions_len}",
            )
            results.append(
                f"{user_value['name']} - {user_score}/{questions_len}"
            )
            if "last_answer" in user_info:
                try:
                    await bot.delete_message(
                        chat_id=int(user_id),
                        message_id=user_info["last_answer"],
                    )
                except Exception as e:
                    print("Ошибка удаления:", e)
        result_text = "\n\n".join(results)
        if result_text:
            await callback.message.edit_text(result_text)
        else:
            await callback.message.edit_text("Пусто")
        data.pop(callback_data[1], None)
        write(data, "active_tests.json")
