from pathlib import Path

from action_extractor import extract_actions


def test_extract_actions_from_sample_notes():
    sample_notes = Path(__file__).resolve().parents[1] / "sample_notes.txt"
    actions = extract_actions(sample_notes.read_text(encoding="utf-8"))

    assert len(actions) == 6
    assert actions[0] == {
        "task": "Share the updated onboarding checklist with the client success team",
        "owner": "Ayesha",
        "due": "2027-01-15",
        "priority": "Medium",
    }
    assert actions[1]["priority"] == "High"
    assert actions[4]["priority"] == "Low"
    assert actions[5]["owner"] == "Unassigned"


def test_yearless_date_uses_current_year_not_2026():
    from action_extractor import find_due_date
    from datetime import date
    assert find_due_date("Call Ali by Nov 12", year=2027) == "2027-11-12"
    assert find_due_date("Call Ali by Nov 12") == f"{date.today().year}-11-12"
    assert find_due_date("Call Ali by Nov 31", year=2027) == ""


def test_dmy_and_iso_due_dates():
    from action_extractor import find_due_date
    assert find_due_date("Call Ali by 19 Jan 2027") == "2027-01-19"
    assert find_due_date("Call Ali by 2027-01-15") == "2027-01-15"
    assert find_due_date("Call Ali soon") == ""


def test_owner_formats_and_priority():
    actions = extract_actions(
        "TODO: Ship the report - Owner: Sara Khan by 2027-01-20 (urgent)\n"
        "Action: Tidy the shared drive - low priority\n"
        "- Book the room - @Omar\n"
        "Just a note, not a task\n")
    assert [(a["owner"], a["priority"]) for a in actions] == [
        ("Sara Khan", "High"), ("Unassigned", "Low"), ("Omar", "Medium")]
    assert actions[0]["due"] == "2027-01-20"
    assert actions[1]["due"] == "No date"


def test_markdown_output_lists_actions():
    from action_extractor import to_markdown
    md = to_markdown(extract_actions("- [ ] Send invoice - @Ayesha by 2027-01-15\n"))
    assert "| 1 | Send invoice | Ayesha | 2027-01-15 | Medium |" in md
    assert "Total: 1 action item(s)." in md
