# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *


class WebJudge(gl.Contract):
    last_url: str
    last_needle: str
    last_found: bool
    checks: u256

    def __init__(self):
        self.last_url = ""
        self.last_needle = ""
        self.last_found = False
        self.checks = u256(0)

    @gl.public.view
    def get_last_url(self) -> str:
        return self.last_url

    @gl.public.view
    def get_last_needle(self) -> str:
        return self.last_needle

    @gl.public.view
    def get_last_found(self) -> bool:
        return self.last_found

    @gl.public.view
    def get_checks(self) -> u256:
        return self.checks

    @gl.public.write
    def check(self, url: str, needle: str) -> None:
        target_url = url
        target_needle = needle.lower()

        def nondet_block():
            web_data = gl.nondet.web.render(target_url, mode='html')
            return target_needle in web_data.lower()

        found = gl.eq_principle.strict_eq(nondet_block)
        self.last_url = url
        self.last_needle = needle
        self.last_found = found
        self.checks = self.checks + u256(1)
