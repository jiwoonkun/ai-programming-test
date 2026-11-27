import numbers

import pytest

from load_scores import load_scores


def _diagnostics(caplog, capsys):
	captured = capsys.readouterr()
	return caplog.text + captured.out + captured.err


def test_load_scores_keeps_valid_rows_in_file_order(tmp_path):
	path = tmp_path / "scores.csv"
	path.write_text(
		'이름,점수\n"최,네번",88\n김하나,90\n김하나,75\n',
		encoding="utf-8",
	)

	result = load_scores(path)

	assert result == [("최,네번", 88), ("김하나", 90), ("김하나", 75)]
	assert all(isinstance(score, numbers.Real) for _, score in result)


def test_load_scores_skips_invalid_rows_and_reports_line_and_reason(
	tmp_path, caplog, capsys
):
	path = tmp_path / "scores.csv"
	path.write_text(
		"이름,점수\n"
		"정상,100\n"
		"초과,105\n"
		"박세찬,\n"
		"문자,만점\n"
		"칸수,80,추가\n"
		",70\n"
		"마지막,0\n",
		encoding="utf-8",
	)

	result = load_scores(path)

	assert result == [("정상", 100), ("마지막", 0)]
	diagnostics = _diagnostics(caplog, capsys)
	for line_number in (3, 4, 5, 6, 7):
		assert str(line_number) in diagnostics
	assert "105" in diagnostics
	assert "박세찬" in diagnostics
	assert "만점" in diagnostics


def test_load_scores_accepts_boundary_scores(tmp_path):
	path = tmp_path / "scores.csv"
	path.write_text("이름,점수\n최저,0\n최고,100\n", encoding="utf-8")

	assert load_scores(path) == [("최저", 0), ("최고", 100)]


def test_load_scores_empty_file_returns_empty_list(tmp_path):
	path = tmp_path / "empty.csv"
	path.write_text("", encoding="utf-8")

	assert load_scores(path) == []


def test_load_scores_malformed_csv_row_does_not_stop_later_rows(tmp_path):
	path = tmp_path / "malformed.csv"
	path.write_text('이름,점수\n"잘못된,80\n정상,70\n', encoding="utf-8")

	result = load_scores(path)

	assert result == [("정상", 70)]


def test_load_scores_missing_file_propagates_file_not_found(tmp_path):
	path = tmp_path / "missing.csv"

	with pytest.raises(FileNotFoundError):
		load_scores(path)
