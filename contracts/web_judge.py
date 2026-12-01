# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *


class WebJudge(gl.Contract):
    """Verify text claims against a live web page under GenLayer consensus.

    Validators fetch the page inside a non-deterministic block and agree, via
    the strict equality principle, on a bitmap of which claims were found.
    The verdict (all / any / majority) is then derived deterministically
    from that agreed bitmap, so the stored result is a consensus fact about
    the page at check time, not a single node's opinion.
    """

    last_url: str
    last_needle: str
    last_found: bool
    checks: u256
    last_found_count: u256
    last_total: u256
    last_bitmap: u256
    last_verdict: bool
    last_mode: str

    def __init__(self):
        self.last_url = ""
        self.last_needle = ""
        self.last_found = False
        self.checks = u256(0)
        self.last_found_count = u256(0)
        self.last_total = u256(0)
        self.last_bitmap = u256(0)
        self.last_verdict = False
        self.last_mode = ""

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

    @gl.public.view
    def get_last_found_count(self) -> u256:
        return self.last_found_count

    @gl.public.view
    def get_last_total(self) -> u256:
        return self.last_total

    @gl.public.view
    def get_last_bitmap(self) -> u256:
        return self.last_bitmap

    @gl.public.view
    def get_last_verdict(self) -> bool:
        return self.last_verdict

    @gl.public.view
    def get_last_mode(self) -> str:
        return self.last_mode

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

    @gl.public.write
    def check_claims(self, url: str, needles: str, mode: str) -> None:
        parts = [p.strip() for p in needles.split('|')]
        parts = [p for p in parts if p != '']
        if len(parts) == 0:
            return
        if len(parts) > 16:
            parts = parts[:16]
        lowered = [p.lower() for p in parts]
        target_url = url

        def nondet_block():
            web_data = gl.nondet.web.render(target_url, mode='html')
            html = web_data.lower()
            bitmap = 0
            for i in range(len(lowered)):
                if lowered[i] in html:
                    bitmap = bitmap + (1 << i)
            return bitmap

        bitmap = gl.eq_principle.strict_eq(nondet_block)
        total = len(parts)
        found_count = 0
        for i in range(total):
            if (bitmap >> i) & 1 == 1:
                found_count = found_count + 1
        m = mode.lower()
        if m == 'all':
            verdict = found_count == total
        elif m == 'any':
            verdict = found_count > 0
        else:
            m = 'majority'
            verdict = found_count * 2 > total
        self.last_url = url
        self.last_needle = needles
        self.last_found = verdict
        self.last_found_count = u256(found_count)
        self.last_total = u256(total)
        self.last_bitmap = u256(bitmap)
        self.last_verdict = verdict
        self.last_mode = m
        self.checks = self.checks + u256(1)
