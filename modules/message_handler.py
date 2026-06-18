from aiogram.types import Message

from .bot_config import bot, dispatcher, users_state, admin_ids
from .work_json import read, write


@dispatcher.message()
async def bot_message(message: Message):
    user_id = str(message.from_user.id)

    if users_state[user_id]["state"] == "enter_code":
        user_info = users_state[user_id]
        users_state[user_id]["code"] = message.text
        bot_message = await bot.edit_message_text(
            "введіть ваше ім'я",
            chat_id=user_id,
            message_id=user_info["message_id"],
        )
        user_info["message_id"] = bot_message.message_id
        users_state[user_id]["state"] = "enter_name"
        await message.delete()

    elif users_state[user_id]["state"] == "enter_name":
        json_data = read("active_tests.json")
        code = users_state[user_id]["code"]
        curent_test = json_data[code]
        users = curent_test["users"]
        # if message.text in users:
        #     await message.answer("Це імʼя вже зайнято")
        #     return
        users[str(message.from_user.id)] = {
            "name": message.text,
            "answers": [],
        }
        lobby_text = "Участники тесту: \n" + "\n".join(
            f"- {user["name"]}" for user in users.values()
        )
        for join_user_id in users.keys():
            await bot.edit_message_text(
            text=lobby_text,
            chat_id=join_user_id,
            message_id=users_state[join_user_id]["message_id"],
        )
        if "admin_message_id" in curent_test:
            admin_message = await bot.edit_message_text(
                text=lobby_text,
                chat_id=admin_ids[0],
                message_id=curent_test["admin_message_id"],
            )
        else:
            admin_message = await bot.send_message(
                text=lobby_text,
                chat_id=admin_ids[0],
            )
            curent_test["admin_message_id"] = admin_message.message_id
        write(data=json_data, json_name="active_tests.json")
        await message.delete()


# "users": {
#     "0453334": {
#         "name": "Kolya",
#         "answers": []
#     }
# }
