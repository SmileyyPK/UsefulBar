"""Szybkie notatki: `notatka kupić mleko`, `notatki`, `notatki usuń 2`.

Notatki są zapisywane lokalnie, w pliku notes.json w katalogu danych
aplikacji. Nic nie jest wysyłane do internetu.
"""
from __future__ import annotations

import json
from datetime import datetime
from typing import List

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result


class NotesPlugin(Plugin):
    name = Text("notes.name")
    description = Text("notes.desc")
    keywords = ["notatka", "note", "notatki", "notes"]
    examples = Text("notes.examples")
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
        self.ctx.notify(t("notes.saved"), text)

    def delete(self, index: int) -> None:
        notes = self.load()
        if 0 <= index < len(notes):
            removed = notes.pop(index)
            self.save(notes)
            self.ctx.notify(t("notes.deleted"), removed["text"])

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip()
        if query.keyword in ("notatka", "note") and args:
            return [Result(title=t("notes.save", text=args), subtitle=t("notes.save_sub"),
                           icon=self.icon, action=lambda: self.add(args), score=10)]

        notes = self.load()
        words = args.split(maxsplit=1)
        if words and words[0].lower() in ("usun", "usuń", "del", "delete"):
            if len(words) > 1 and words[1].isdigit() and 1 <= int(words[1]) <= len(notes):
                i = int(words[1]) - 1
                return [Result(title=t("notes.delete", n=i + 1, text=notes[i]["text"]),
                               subtitle=t("notes.delete_sub"), icon="🗑️",
                               action=lambda: self.delete(i), score=10)]
            return self.error(t("notes.err.number"))

        needle = ""
        if words and words[0].lower() in ("szukaj", "find", "search"):
            needle = words[1].lower() if len(words) > 1 else ""
        if not notes:
            return [Result(title=t("notes.empty"), subtitle=t("notes.empty_sub"),
                           icon=self.icon, complete_to=t("notes.new"), hide_after=False)]
        results = []
        for i, note in enumerate(notes):
            if needle and needle not in note["text"].lower():
                continue
            results.append(Result(
                title=f"{i + 1}. {note['text']}",
                subtitle=t("notes.item_sub", created=note["created"].replace("T", " "), n=i + 1),
                icon=self.icon, copy_text=note["text"], score=i))
        results.append(Result(title=t("notes.open_file"), icon="📂",
                              action=lambda: self.ctx.open_path(str(self.path)), score=-10))
        return results
