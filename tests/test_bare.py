import asyncio

from gandalf.bare import bare
from gandalf.native.shell import install as installing


def test_a_bare_environment_keeps_only_the_six_inherited_names(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "ds-test")
    env = bare(EXTRA="1")
    assert "OPENAI_API_KEY" not in env and "DEEPSEEK_API_KEY" not in env
    assert set(env) <= {"HOME", "LOGNAME", "PATH", "SHELL", "TERM", "USER", "EXTRA"} and env["EXTRA"] == "1"


async def test_pip_install_is_started_with_no_keys(monkeypatch, home):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    seen = {}

    class Done:
        returncode = 0

        async def communicate(self):
            return b"ok", None

    async def fake_exec(*command, **options):
        seen["env"] = options["env"]
        return Done()

    monkeypatch.setattr(asyncio, "create_subprocess_exec", fake_exec)
    monkeypatch.setattr(installing, "python", lambda kit: "python")
    from gandalf.native import Kit
    from gandalf.gate import Doorkeeper, FixedGate
    await installing.install(Kit(home, Doorkeeper(FixedGate(True))), "requests==2.32.3")
    assert "OPENAI_API_KEY" not in seen["env"]
