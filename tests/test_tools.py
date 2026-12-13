import sqlite3

import pytest

import tools


def test_search_notes(tmp_path):
    (tmp_path / "a.md").write_text("Trigeminal nerve notes\nunrelated line\n")
    (tmp_path / "b.txt").write_text("nerve imaging protocol\n")
    (tmp_path / "skip.py").write_text("nerve")
    hits = tools.search_notes("nerve", str(tmp_path))
    assert {h["file"] for h in hits} == {"a.md", "b.txt"}
    assert tools.search_notes("nerve imaging", str(tmp_path))[0]["file"] == "b.txt"


def test_search_notes_validation(tmp_path):
    with pytest.raises(ValueError):
        tools.search_notes("x", str(tmp_path / "missing"))
    with pytest.raises(ValueError):
        tools.search_notes("   ", str(tmp_path))


def test_summarize_csv(tmp_path):
    f = tmp_path / "d.csv"
    f.write_text("age,group\n30,a\n40,b\n,a\n")
    s = tools.summarize_csv(str(f))
    assert s["rows"] == 3
    assert s["columns"]["age"]["type"] == "numeric"
    assert s["columns"]["age"]["missing"] == 1
    assert s["columns"]["age"]["mean"] == 35.0
    assert s["columns"]["group"]["top"][0] == ("a", 2)


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "t.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE p (id INTEGER, name TEXT)")
    conn.executemany("INSERT INTO p VALUES (?, ?)", [(i, f"n{i}") for i in range(5)])
    conn.commit()
    conn.close()
    return str(path)


def test_query_sqlite_select(db):
    r = tools.query_sqlite(db, "SELECT * FROM p ORDER BY id", max_rows=3)
    assert r["columns"] == ["id", "name"]
    assert len(r["rows"]) == 3 and r["truncated"] is True


@pytest.mark.parametrize(
    "sql", ["DROP TABLE p", "DELETE FROM p", "SELECT 1; DROP TABLE p", "INSERT INTO p VALUES (9,'x')"]
)
def test_query_sqlite_rejects_writes(db, sql):
    with pytest.raises(ValueError):
        tools.query_sqlite(db, sql)
