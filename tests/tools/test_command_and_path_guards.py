"""Regressions for command-argument, id and media-path checks."""
import pytest
from fastapi import HTTPException

from backlot.server import _safe_project_file
from tools.base_tool import assert_safe_batch_args
from tools.video.video_compose import VideoCompose


@pytest.mark.parametrize("args", [
    ["a%CMDCMDLINE:z=", "b & echo x & rem %"],
    ["%PATH%"],
    ['say "hi"'],
    ["a&b"],
])
def test_batch_guard_rejects(args):
    with pytest.raises(ValueError):
        assert_safe_batch_args(["npx.cmd", *args])


def test_batch_guard_allows_one_percent_and_exe():
    assert_safe_batch_args(["npx.cmd", "--concurrency=50%", "a b & c"])
    assert_safe_batch_args(["ffmpeg.exe", "%a%", "a&b"])


@pytest.mark.parametrize("comp_id", ["--config", "-x", "Main&ver"])
def test_atelier_rejects_option_like_composition_id(comp_id):
    result = VideoCompose()._render_via_atelier(
        {}, {"bespoke": {"entry": "index.tsx", "composition_id": comp_id}}
    )
    assert not result.success
    assert "composition_id" in result.error


@pytest.mark.parametrize("path", [
    "\\\\host\\share\\x.png", "//host/share/x.png", "/etc/passwd",
    "C:/x.png", "a\\..\\x.png", "../x.png",
])
def test_media_path_rejected(tmp_path, path):
    with pytest.raises(HTTPException) as exc:
        _safe_project_file(tmp_path, path)
    assert exc.value.status_code == 403


def test_media_path_inside_project(tmp_path):
    assert _safe_project_file(tmp_path, "assets/x.png") == (tmp_path / "assets" / "x.png").resolve()
