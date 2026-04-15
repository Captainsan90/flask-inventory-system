from types import SimpleNamespace
from unittest.mock import Mock, patch

import cli


def test_cli_list(monkeypatch, capsys):
    response = Mock()
    response.json.return_value = {"count": 1, "items": [{"id": 1}]}
    with patch("cli.requests.request", return_value=response) as mock_req:
        cli.main(["list"])
    captured = capsys.readouterr()
    assert '"count": 1' in captured.out
    mock_req.assert_called_once()


def test_cli_add_builds_payload(monkeypatch, capsys):
    response = Mock()
    response.json.return_value = {"id": 3, "name": "Rice"}
    with patch("cli.requests.request", return_value=response) as mock_req:
        cli.main(["add", "--name", "Rice", "--quantity", "2", "--price", "1.5"])
    captured = capsys.readouterr()
    assert '"name": "Rice"' in captured.out
    mock_req.assert_called_once()


def test_cli_update_requires_field(capsys):
    try:
        cli.main(["update", "1"])
    except SystemExit as exc:
        assert exc.code == 2
    captured = capsys.readouterr()
    assert "provide at least one field" in captured.err.lower()
