"""Szybkie notatki: `notatka kupić mleko`, `notatki`, `notatki usuń 2`.

Notatki są zapisywane lokalnie, w pliku notes.json w katalogu danych
aplikacji. Nic nie jest wysyłane do internetu.
"""
from __future__ import annotations

import json
from datetime import datetime
from typing import List

from ..plugin_base import Plugin, Query, Result


class NotesPlugin(Plugin):
    name = "Notatki"
    description = "szybkie notatki zapisywane lokalnie"
    keywords = ["notatka", "note", "notatki", "notes"]
    examples = ["notatka zadanie z matmy na piątek", "notatki", "notatki szukaj matma"]
    icon = "📝"

    @property
    def path(self):
        return self.ctx.data_dir / "notes.json"

    def load(self) -> List[dict]:
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []

    def save(self, notes: List[dict]) -> None:
        self.path.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")

    def add(self, text: str) -> None:
        notes = self.load()
        notes.append({"text": text, "created": datetime.now().isoformat(timespec="minutes")})
        self.save(notes)
        self.ctx.notify("Notatka zapisana", text)

    def delete(self, index: int) -> None:
        notes = self.load()
        if 0 <= index < len(notes):
            removed = notes.pop(index)
            self.save(notes)
            self.ctx.notify("Notatka usunięta", removed["text"])

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip()
        if query.keyword in ("notatka", "note") and args:
            return [Result(title=f"Zapisz notatkę: {args}", subtitle="Enter, aby zapisać",
                           icon=self.icon, action=lambda: self.add(args), score=10)]

        notes = self.load()
        words = args.split(maxsplit=1)
        if words and words[0].lower() in ("usun", "usuń", "del"):
            if len(words) > 1 and words[1].isdigit() and 1 <= int(words[1]) <= len(notes):
                i = int(words[1]) - 1
                return [Result(title=f"Usuń notatkę {i + 1}: {notes[i]['text']}",
                               subtitle="Enter, aby usunąć", icon="🗑️",
                               action=lambda: self.delete(i), score=10)]
            return self.error("Podaj numer notatki, np. „notatki usuń 2”")

        needle = ""
        if words and words[0].lower() in ("szukaj", "find"):
            needle = words[1].lower() if len(words) > 1 else ""
        if not notes:
            return [Result(title="Nie masz jeszcze notatek",
                           subtitle="Wpisz „notatka treść”, żeby dodać pierwszą",
                           icon=self.icon, complete_to="notatka ", hide_after=False)]
        results = []
        for i, note in enumerate(notes):
            if needle and needle not in note["text"].lower():
                continue
            results.append(Result(
                title=f"{i + 1}. {note['text']}",
                subtitle=f"{note['created'].replace('T', ' ')} · Enter kopiuje · „notatki usuń {i + 1}” usuwa",
                icon=self.icon, copy_text=note["text"], score=i))
        results.append(Result(title="Otwórz plik z notatkami", icon="📂",
                              action=lambda: self.ctx.open_path(str(self.path)), score=-10))
        return results
