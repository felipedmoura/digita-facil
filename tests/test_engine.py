import random
import time

import pytest

from digita_facil.engine import (
    SPEED_PRESETS, AstralIndex, JobEvent, TypingJob, TypingSettings,
    estimate_seconds, format_duration, normalize_text,
)


def fast(**kw) -> TypingSettings:
    return TypingSettings(delay_ms=0, humanize=False, failsafe=False, **kw)


def run(text, backend, events, **kw):
    job = TypingJob(text, fast(**kw), backend, events, own_window=1)
    job.resume()
    events.wait_for(JobEvent.FINISHED)
    job.join(2)
    return job


def wait_until(cond, timeout=3.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if cond():
            return True
        time.sleep(0.005)
    return False


class TestTyping:
    def test_types_whole_text(self, backend, events):
        text = "Olá, ação — ✓ 😀\nfim"
        job = run(text, backend, events)
        assert backend.output == text
        assert job.pos == job.total

    def test_empty_text_finishes_immediately(self, backend, events):
        run("", backend, events)
        assert backend.output == ""

    def test_skip_indent(self, backend, events):
        run("def f():\n    return 1\n\tx", backend, events, skip_indent=True)
        assert backend.output == "def f():\nreturn 1\nx"

    def test_flags_are_forwarded(self, backend, events):
        run("a\n", backend, events, shift_enter=True, vk_mode=True)
        assert backend.calls == [("a", True, True), ("\n", True, True)]

    def test_does_not_start_before_resume(self, backend, events):
        TypingJob("abc", fast(), backend, events)
        time.sleep(0.1)
        assert backend.output == ""


class TestControl:
    def test_pause_stops_and_resume_continues(self, backend, events):
        settings = TypingSettings(delay_ms=5, humanize=False, failsafe=False)
        job = TypingJob("x" * 200, settings, backend, events)
        job.resume()
        assert wait_until(lambda: job.pos >= 5)
        job.pause()
        frozen = job.pos
        time.sleep(0.1)
        assert job.pos == frozen and len(backend.output) == frozen
        job.resume()
        events.wait_for(JobEvent.FINISHED)
        assert backend.output == "x" * 200

    def test_cancel_stops_without_finishing(self, backend, events):
        settings = TypingSettings(delay_ms=5, humanize=False, failsafe=False)
        job = TypingJob("y" * 500, settings, backend, events)
        job.resume()
        assert wait_until(lambda: job.pos >= 3)
        job.cancel()
        job.join(2)
        assert job.cancelled and job.pos < 500
        assert all(k is not JobEvent.FINISHED for k, _ in events.events)

    def test_seek_requires_pause(self, backend, events):
        job = TypingJob("abc", fast(), backend, events)
        job.resume()
        events.wait_for(JobEvent.FINISHED)
        job2 = TypingJob("abc", TypingSettings(delay_ms=1000), backend, events)
        job2.resume()
        with pytest.raises(RuntimeError):
            job2.seek(0)
        job2.cancel()

    def test_seek_rewinds(self, backend, events):
        settings = TypingSettings(delay_ms=5, humanize=False, failsafe=False)
        job = TypingJob("abcdefghij", settings, backend, events)
        job.resume()
        assert wait_until(lambda: job.pos >= 4)
        job.pause()
        typed = backend.output
        job.seek(1)
        job.resume()
        events.wait_for(JobEvent.FINISHED)
        assert backend.output == typed + "bcdefghij"

    def test_seek_is_clamped(self, backend, events):
        job = TypingJob("abc", fast(), backend, events)
        job.seek(99)
        assert job.pos == 3
        job.seek(-5)
        assert job.pos == 0


class TestSafety:
    def test_auto_pause_when_own_window_focused(self, backend, events):
        backend.foreground = 1
        job = TypingJob("abc", fast(), backend, events, own_window=1)
        job.resume()
        reason = events.wait_for(JobEvent.AUTO_PAUSED)
        assert "foco" in reason
        assert backend.output == "" and not job.running
        backend.foreground = 2
        job.resume()
        events.wait_for(JobEvent.FINISHED)
        assert backend.output == "abc"

    def test_failsafe_corner(self, backend, events):
        backend.corner = True
        job = TypingJob("abc", TypingSettings(delay_ms=0, humanize=False), backend, events)
        job.resume()
        assert "failsafe" in events.wait_for(JobEvent.AUTO_PAUSED)
        assert backend.output == ""
        job.cancel()

    def test_waits_while_modifier_is_held(self, backend, events):
        backend.modifiers = True
        job = TypingJob("abc", fast(), backend, events)
        job.resume()
        time.sleep(0.15)
        assert backend.output == "" and job.running
        backend.modifiers = False
        events.wait_for(JobEvent.FINISHED)
        assert backend.output == "abc"

    def test_backend_error_is_reported(self, events):
        class Broken:
            def send_char(self, *a, **k): raise OSError("falhou")
            def foreground_window(self): return None
            def modifiers_down(self): return False
            def cursor_in_corner(self): return False

        job = TypingJob("a", fast(), Broken(), events)
        job.resume()
        assert "falhou" in events.wait_for(JobEvent.FAILED)


class TestTiming:
    def test_fixed_delay_without_humanize(self):
        job = TypingJob("", TypingSettings(delay_ms=40, humanize=False), None, None)
        assert job.delay_after("a") == pytest.approx(0.04)

    def test_humanized_delay_is_longer_after_punctuation(self):
        settings = TypingSettings(delay_ms=50, humanize=True)
        job = TypingJob("", settings, None, None, rng=random.Random(1))
        letters = [job.delay_after("a") for _ in range(200)]
        periods = [job.delay_after(".") for _ in range(200)]
        assert min(letters) >= 0.025 and max(letters) <= 0.08
        assert sum(periods) / 200 > sum(letters) / 200 + 0.1

    def test_presets_are_ordered(self):
        values = [SPEED_PRESETS[k] for k in ("lenta", "natural", "rapida", "turbo")]
        assert values == sorted(values, reverse=True)

    def test_estimate_and_format(self):
        assert estimate_seconds(100, TypingSettings(delay_ms=100, humanize=False)) == 10
        assert format_duration(5) == "00:05"
        assert format_duration(125) == "02:05"
        assert format_duration(3725) == "1:02:05"


class TestHelpers:
    def test_normalize_text(self):
        assert normalize_text("a\r\nb\rc\n") == "a\nb\nc\n"

    def test_astral_index_roundtrip(self):
        text = "a😀b😀c"
        idx = AstralIndex(text)
        assert [idx.to_tk(i) for i in range(len(text) + 1)] == [0, 1, 3, 4, 6, 7]
        assert [idx.from_tk(idx.to_tk(i)) for i in range(len(text) + 1)] == list(range(len(text) + 1))

    def test_astral_index_disabled(self):
        idx = AstralIndex("😀😀", enabled=False)
        assert idx.to_tk(2) == 2 and idx.from_tk(2) == 2


class TestTypos:
    def test_typos_are_corrected(self, backend, events):
        job = TypingJob("Casa azul", fast(typos=True), backend, events, rng=random.Random(3))
        job.TYPO_RATE = 1.0  # erra toda letra possível
        job.resume()
        events.wait_for(JobEvent.FINISHED, timeout=15)
        assert backend.output == "Casa azul"
        assert sum(1 for c in backend.calls if c[0] == "<BS>") == 8  # 8 letras

    def test_wrong_key_is_a_neighbor_and_keeps_case(self, backend, events):
        job = TypingJob("", fast(typos=True), backend, events, rng=random.Random(0))
        job.TYPO_RATE = 1.0
        assert job._typo_for("G") in ("F", "H")
        assert job._typo_for("ç") is None and job._typo_for("1") is None

    def test_no_typos_when_disabled(self, backend, events):
        job = TypingJob("abc", fast(), backend, events)
        job.TYPO_RATE = 1.0
        job.resume()
        events.wait_for(JobEvent.FINISHED)
        assert all(c[0] != "<BS>" for c in backend.calls)
