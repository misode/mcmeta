import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import main


def fake_run_factory(push_returncode):
	calls = []

	def fake_run(argv, *args, check=False, **kwargs):
		calls.append(argv)
		returncode = push_returncode if argv[:2] == ['git', 'push'] else 0
		result = subprocess.CompletedProcess(argv, returncode, stdout=b'', stderr=b'')
		if check and returncode != 0:
			raise subprocess.CalledProcessError(returncode, argv)
		return result

	return fake_run, calls


@pytest.fixture
def export_dir(tmp_path, monkeypatch):
	(tmp_path / 'data').mkdir()
	monkeypatch.chdir(tmp_path)
	return tmp_path


def test_failed_push_is_not_reported_as_pushed(export_dir, monkeypatch, capsys):
	fake_run, calls = fake_run_factory(push_returncode=1)
	monkeypatch.setattr(main.subprocess, 'run', fake_run)
	with pytest.raises(subprocess.CalledProcessError):
		main.create_commit(None, None, True, False, ('data',), None)
	assert ['git', 'push', '-q', '--tags', 'origin', 'data'] in calls
	assert 'Pushed to' not in capsys.readouterr().out


def test_successful_push_is_reported(export_dir, monkeypatch, capsys):
	fake_run, _ = fake_run_factory(push_returncode=0)
	monkeypatch.setattr(main.subprocess, 'run', fake_run)
	main.create_commit(None, None, True, False, ('data',), None)
	assert 'Pushed to data branch' in capsys.readouterr().out
