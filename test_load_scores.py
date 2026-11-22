import pytest

from load_scores import load_scores


def 쓰기(tmp_path, 내용, 이름="임시.csv"):
    path = tmp_path / 이름
    path.write_text(내용, encoding="utf-8")
    return path


def test_정상_파일을_읽는다(tmp_path):
    path = 쓰기(tmp_path, "name,score\n김하나,88\n이둘,75\n")
    kept, skipped = load_scores(path)
    assert kept == [("김하나", 88), ("이둘", 75)]
    assert skipped == []


def test_빈_줄은_건너뛴다(tmp_path):
    path = 쓰기(tmp_path, "name,score\n\n김하나,88\n")
    kept, skipped = load_scores(path)
    assert kept == [("김하나", 88)]
    assert skipped == []


def test_이름에_쉼표가_있어도_한_덩어리로_읽는다(tmp_path):
    path = 쓰기(tmp_path, 'name,score\n"최,네번",88\n')
    kept, skipped = load_scores(path)
    assert kept == [("최,네번", 88)]


def test_같은_이름이_두_번_나와도_둘_다_남긴다(tmp_path):
    path = 쓰기(tmp_path, "name,score\n김하나,90\n김하나,75\n")
    kept, skipped = load_scores(path)
    assert kept == [("김하나", 90), ("김하나", 75)]


def test_빈_점수는_빼고_이유를_남긴다(tmp_path):
    path = 쓰기(tmp_path, "name,score\n박세찬,\n")
    kept, skipped = load_scores(path)
    assert kept == []
    assert skipped == [(2, "박세찬,", "점수가 비어 있음")]


def test_없는_파일이면_오류가_난다(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_scores(tmp_path / "없는파일.csv")


def test_헤더만_있으면_빈_결과가_나온다(tmp_path):
    path = 쓰기(tmp_path, "name,score\n")
    assert load_scores(path) == ([], [])


@pytest.mark.parametrize("점수, 유효한가", [
    (-1, False),    # 경계 바로 아래
    (0, True),      # 아래쪽 경계
    (100, True),    # 위쪽 경계
    (101, False),   # 경계 바로 위
])
def test_점수_경계값(tmp_path, 점수, 유효한가):
    path = 쓰기(tmp_path, f"name,score\n김하나,{점수}\n")
    kept, skipped = load_scores(path)
    assert (len(kept) == 1) == 유효한가
