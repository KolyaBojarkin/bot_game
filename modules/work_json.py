import json


def read(json_name: str) -> dict:
    with open(file=f"data/{json_name}", mode="r", encoding="utf-8") as file:
        data = json.load(file)
        return data


def write(data: dict, json_name: str):
    with open(file=f"data/{json_name}", mode="w", encoding="utf-8") as file:
        file.write(json.dumps(data, ensure_ascii=False, indent=4))
