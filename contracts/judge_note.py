# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *


class JudgeNote(gl.Contract):
    note: str
    updates: u256

    def __init__(self, initial_note: str):
        self.note = initial_note
        self.updates = u256(0)

    @gl.public.view
    def get_note(self) -> str:
        return self.note

    @gl.public.view
    def get_updates(self) -> u256:
        return self.updates

    @gl.public.write
    def set_note(self, new_note: str) -> None:
        self.note = new_note
        self.updates = self.updates + u256(1)
