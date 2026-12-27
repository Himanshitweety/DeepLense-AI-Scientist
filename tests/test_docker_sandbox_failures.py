import subprocess

import pytest

from dlens.tools import _sandbox

# test for L567
@pytest.mark.parametrize("reply", ["no JSON", "[]", "[{}]", "null"])
def test_bad_answer(monkeypatch, tmp_path, reply):
    monkeypatch.setenv("DLENS_SANDBOX_DIR", str(tmp_path))
    commands = []

    def fake_docker(cmd, **kwargs):
        commands.append(cmd[1])  
        return subprocess.CompletedProcess(cmd, 0, reply, "")

    monkeypatch.setattr(_sandbox.subprocess, "run", fake_docker)

    result = _sandbox.DockerSandbox("lens:1").run("print('hi')")

    assert result.ok is False
    assert result.error == "docker image inspect returned invalid metadata"
    assert commands == ["image"]  

# test for 561 

@pytest.mark.parametrize(
    "code, message, expected",
    [
        (1, "Cannot connect to the Docker daemon", "Cannot connect to the Docker daemon"),
            (125, "", "docker image inspect exited with code 125"),
    ],
)
def test_inspect_fails(monkeypatch, tmp_path, code, message, expected):
    monkeypatch.setenv("DLENS_SANDBOX_DIR", str(tmp_path))
    commands = []

    def fake_docker(cmd, **kwargs):
        commands.append(cmd[1])
        return subprocess.CompletedProcess(cmd, code, "", message)

    monkeypatch.setattr(_sandbox.subprocess, "run", fake_docker)

    result = _sandbox.DockerSandbox("lens:1").run("print('hi')")

    assert result.ok is False
    assert result.error == expected
    assert commands == ["image"]