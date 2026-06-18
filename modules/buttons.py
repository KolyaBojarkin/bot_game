from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def code_button(test_name: str):
    button = InlineKeyboardButton(
        text="Отримати код тесту", callback_data=f"get_code/{test_name}"
    )
    list_buttons = [[button]]
    buttons = InlineKeyboardMarkup(inline_keyboard=list_buttons)
    return buttons


def test_start_button(code: int):
    button = InlineKeyboardButton(
        text="Запустити тестування", callback_data=f"start/{code}"
    )
    list_buttons = [[button]]
    buttons = InlineKeyboardMarkup(inline_keyboard=list_buttons)
    return buttons


def test_options(options: list, code: int, true_answer: str):
    list_buttons = []
    for option in options:
        if option == true_answer:
            button = InlineKeyboardButton(
                text=option, callback_data=f"answer/{option}/{code}/1"
            )
        else:
            button = InlineKeyboardButton(
                text=option, callback_data=f"answer/{option}/{code}/0"
            )
        list_buttons.append([button])
    buttons = InlineKeyboardMarkup(inline_keyboard=list_buttons)
    return buttons


def next_question(question_index: int, code: int):
    button = InlineKeyboardButton(
        text="Наступне питання",
        callback_data=f"next_question/{int(question_index) + 1}/{code}",
    )
    list_buttons = [[button]]
    buttons = InlineKeyboardMarkup(inline_keyboard=list_buttons)
    return buttons


def end_test(code: int):
    button = InlineKeyboardButton(
        text="Закiнчення Тесту", callback_data=f"end_test/{code}"
    )
    list_buttons = [[button]]
    buttons = InlineKeyboardMarkup(inline_keyboard=list_buttons)
    return buttons
