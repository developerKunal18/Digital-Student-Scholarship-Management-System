import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

FILES = {
    "students": DATA_DIR / "students.json",
    "scholarships": DATA_DIR / "scholarships.json",
    "applications": DATA_DIR / "applications.json",
}


def initialize_storage():
    DATA_DIR.mkdir(exist_ok=True)

    for file_path in FILES.values():
        if not file_path.exists():
            file_path.write_text("[]", encoding="utf-8")


def load_data(collection):
    if collection not in FILES:
        raise ValueError("Unknown data collection.")

    initialize_storage()
    file_path = FILES[collection]

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError(f"{file_path.name} must contain a JSON list.")

        return data

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in {file_path.name}. Please repair the file."
        ) from error


def save_data(collection, data):
    if collection not in FILES:
        raise ValueError("Unknown data collection.")

    initialize_storage()
    file_path = FILES[collection]
    temporary_file = file_path.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    temporary_file.replace(file_path)
