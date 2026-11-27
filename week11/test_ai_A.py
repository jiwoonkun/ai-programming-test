import pytest

from load_scores import load_scores


def test_load_scores_accepts_valid_scores_and_boundary_values(tmp_path):
	path = tmp_path / "scores.csv"
	path.write_text(
		"name,score\nAlice,0\nBob,100\n  Carol  , 75 \n",
		encoding="utf-8",
	)

	assert load_scores(path) == ([
		("Alice", 0),
		("Bob", 100),
		("Carol", 75),
	], [])


def test_load_scores_skips_invalid_rows_with_line_numbers_and_reasons(tmp_path):
	path = tmp_path / "invalid.csv"
	path.write_text(
		"name,score\n"
		"\n"                         # blank lines are ignored
		",50\n"                     # empty name
		"Sue,\n"                    # empty score
		"Pat,abc\n"                 # non-integer
		"Low,-1\n"                  # below range
		"High,101\n"                # above range
		"A,1,extra\n"               # too many columns
		"OnlyName\n",               # too few columns
		encoding="utf-8",
	)

	kept, skipped = load_scores(path)

	assert kept == []
	assert skipped == [
		(3, ",50", "이름이 비어 있음"),
		(4, "Sue,", "점수가 비어 있음"),
		(5, "Pat,abc", "점수가 정수가 아님"),
		(6, "Low,-1", "점수가 0~100 밖"),
		(7, "High,101", "점수가 0~100 밖"),
		(8, "A,1,extra", "열 개수가 2가 아님"),
		(9, "OnlyName", "열 개수가 2가 아님"),
	]


@pytest.mark.parametrize("contents", ["", "name,score\n", "name,score\n\n"])
def test_load_scores_with_no_data_returns_empty_results(tmp_path, contents):
	path = tmp_path / "empty.csv"
	path.write_text(contents, encoding="utf-8")

	assert load_scores(path) == ([], [])


def test_load_scores_propagates_file_open_error(tmp_path):
	path = tmp_path / "missing.csv"

	with pytest.raises(FileNotFoundError):
		load_scores(path)
