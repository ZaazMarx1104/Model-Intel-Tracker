from pathlib import Path


def test_dashboard_contains_search_family_filter_and_links():
    source = Path("app.py").read_text(encoding="utf-8")
    assert "Search models or publishers" in source
    assert "Model family" in source
    assert "LinkColumn" in source

