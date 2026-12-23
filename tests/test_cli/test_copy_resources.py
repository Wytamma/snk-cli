from pathlib import Path
from types import SimpleNamespace

import pytest

from snk_cli.subcommands.run import RunApp


def make_run_app(workflow_dir: Path) -> RunApp:
    app = object.__new__(RunApp)
    app.verbose = False
    app.workflow = SimpleNamespace(path=workflow_dir)
    return app


@pytest.fixture()
def workflow_dir(tmp_path: Path) -> Path:
    workflow = tmp_path / "workflow"
    resources = workflow / "resources"
    resources.mkdir(parents=True)
    (resources / "data.txt").write_text("data")
    return workflow


def test_copy_resources_copies_workflow_resources(workflow_dir, tmp_path, monkeypatch):
    work_dir = tmp_path / "run"
    work_dir.mkdir()
    monkeypatch.chdir(work_dir)

    app = make_run_app(workflow_dir)
    with app._copy_resources([], cleanup=True):
        assert (work_dir / "resources" / "data.txt").read_text() == "data"

    assert not (work_dir / "resources").exists()


def test_copy_resources_skips_dangling_symlink(workflow_dir, tmp_path, monkeypatch):
    work_dir = tmp_path / "run"
    work_dir.mkdir()
    existing = work_dir / "resources"
    existing.symlink_to(workflow_dir / "missing-resources")
    monkeypatch.chdir(work_dir)

    app = make_run_app(workflow_dir)
    with app._copy_resources([], cleanup=True):
        assert existing.is_symlink()

    assert existing.is_symlink()
