"""Exercise cycle timing with a fake clock and no hardware connections."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def runner(monkeypatch, tmp_path):
    root = Path(__file__).resolve().parents[2]
    monkeypatch.syspath_prepend(str(root / "commander"))
    monkeypatch.syspath_prepend(str(root / "scripter"))
    module = importlib.import_module("commander")
    scripter = importlib.import_module("lusee_script").Scripter
    clock = SimpleNamespace(now=0.0)
    messages = []
    sent = []
    events = []

    def monotonic():
        clock.now += 0.1
        return clock.now

    def send_command(cmd, arg):
        sent.append((clock.now, (cmd, arg)))
        clock.now += 0.2  # Model the DCB backend's blocking send delay.

    monkeypatch.setattr(module.time, "monotonic", monotonic)
    commander = module.Commander.__new__(module.Commander)
    commander.backend = SimpleNamespace(
        run=lambda: events.append(("run", clock.now)),
        stop=lambda: events.append(("stop", clock.now)),
        send_command=send_command,
        eos_flag=False,
    )
    commander.clog = SimpleNamespace(
        logt=lambda msg: messages.append((clock.now, msg)),
        runtime=lambda: int(clock.now),
    )
    commander.session = str(tmp_path)
    commander.s = None
    commander.awg = None
    return commander, scripter, sent, messages, events


@pytest.mark.parametrize("wait", [None, "forever", "eos", "long"])
def test_cycle_enforces_deadline_and_collects_through_shutdown(runner, wait):
    commander, scripter, sent, messages, events = runner
    script = scripter()
    script.start()
    if wait == "forever":
        script.wait(-1)
    elif wait == "eos":
        script.wait_eos()
    elif wait == "long":
        script.wait(6000)
        script.wait(6000)
    if wait is not None:
        script.stop()  # Must never be reached before the cycle deadline.
    original = list(script.script)
    commander.script = script.script

    commander.run(dcb_cycle=7200)

    reboot = scripter()
    reboot.reboot_hard()
    shutdown = scripter()
    shutdown.time_to_die()
    assert [cmd for _, cmd in sent] == reboot.script + original[:1] + shutdown.script
    started = next(t for t, msg in messages if "Boot wait complete" in msg)
    assert 10 <= started - sent[len(reboot.script) - 1][0] < 11
    assert 0 <= sent[len(reboot.script)][0] - started < 0.2
    shutdown_time = sent[-1][0]
    assert 7200 <= shutdown_time - started < 7200.2
    assert events[0][0] == "run"
    assert events[-1][0] == "stop"
    assert 30 <= events[-1][1] - shutdown_time < 31
    assert (Path(commander.session) / "runtime").exists()


def test_run_without_cycle_keeps_original_commands(runner):
    commander, scripter, sent, _, events = runner
    script = scripter()
    script.start()
    script.wait(1)
    script.stop()
    expected = [script.script[0], script.script[-1]]
    commander.script = script.script

    commander.run()

    assert [cmd for _, cmd in sent] == expected
    assert events[-1][1] < 5


@pytest.mark.parametrize("duration", [0, -1])
def test_cycle_rejects_nonpositive_duration_before_backend_start(runner, duration):
    commander, _, _, _, events = runner
    with pytest.raises(ValueError, match="positive"):
        commander.run(dcb_cycle=duration)
    assert events == []
