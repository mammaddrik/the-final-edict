
import json
from pathlib import Path
from typing import Any


class DialogueManager:
    def __init__(self, dialogue_file: Path) -> None:
        with dialogue_file.open(
            encoding="utf-8"
        ) as file:
            data: dict[str, Any] = json.load(file)

        self.characters: dict[str, dict[str, Any]] = (
            data["characters"]
        )

        self.dialogues: list[dict[str, str]] = (
            data["dialogues"]
        )

        self.current_index = 0
        self.finished = not bool(self.dialogues)

    @property
    def current_dialogue(self) -> dict[str, str] | None:
        if self.finished:
            return None

        return self.dialogues[self.current_index]

    @property
    def current_character(self) -> str:
        dialogue = self.current_dialogue

        if dialogue is None:
            return ""

        character_id = dialogue["character"]
        character = self.characters[character_id]

        if not character.get("show_name", True):
            return ""

        return str(character["name"])

    @property
    def current_text(self) -> str:
        dialogue = self.current_dialogue

        if dialogue is None:
            return ""

        return dialogue["text"]

    def next_dialogue(self) -> None:
        if self.finished:
            return

        self.current_index += 1

        if self.current_index >= len(self.dialogues):
            self.finished = True
