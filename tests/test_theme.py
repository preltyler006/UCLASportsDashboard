"""HTML helpers in theme.py and field_graphic.py: formatting, escaping and the small rules they encode."""
import json

import pytest

import field_graphic
import theme


@pytest.mark.parametrize("record, pct", [("8-4", 8 / 12), ("8-4-1", 8.5 / 13), ("0-0", None), ("", None),
                                         ("abc", None), ("3-1-1-1", None)])
def test_win_pct(record, pct):
    assert theme.win_pct(record) == (pytest.approx(pct) if pct is not None else None)


def test_record_color_runs_red_to_green():
    assert theme.record_color("0-10") == "hsl(0, 75%, 84%)"
    assert theme.record_color("5-5") == "hsl(60, 75%, 84%)"
    assert theme.record_color("10-0") == "hsl(120, 75%, 84%)"
    assert theme.record_color("") is None


def test_win_meter_is_empty_without_a_number():
    assert theme.win_meter("") == "" and theme.win_meter(None) == ""
    assert "56.1%" in theme.win_meter("56.1")


def box(**kw):
    return theme.box_score({"line": {}}, "MICH", **kw)


def test_box_score_marks_the_forecast_that_favored_the_winner():
    html = box(pregame=(False, [("ESPN", "16.7"), ("Our Elo", 62.0)]))   # UCLA lost
    assert 'class="hit" title="Favored the winner">16.7%' in html
    assert '<b>62.0%</b>' in html


def test_box_score_never_marks_an_exact_fifty_or_a_tie():
    assert "hit" not in box(pregame=(True, [("ESPN", "50.0")]))
    assert "hit" not in box(pregame=(None, [("ESPN", "70.0")]))           # a tie: nobody called it


def test_box_score_skips_the_pregame_line_when_there_are_no_numbers():
    assert "Pregame" not in box(pregame=(True, [("ESPN", ""), ("Our Elo", "")]))


def test_box_score_shows_a_photo_field_and_escapes_its_credit():
    html = box(photo_field=("<svg></svg>", "Photo: A <b>Person</b>, CC BY-SA 4.0"))
    assert '<div class="field-art"><svg></svg>' in html
    assert "A &lt;b&gt;Person&lt;/b&gt;" in html


def test_forecast_check_highlights_the_lower_brier_score():
    html = theme.forecast_check([("ESPN", 8, 0.192), ("Our Elo", 9, 0.213)], 13)
    assert '<td class="best"><b>0.192</b>' in html and '<td class=""><b>0.213</b>' in html
    assert "<b>9</b>/13" in html


def test_game_rows_with_box_scores_share_one_accordion_name_and_escape_names():
    html = theme.game_row("Sat", "Nov 21", "Away", "<script>x</script>", "", "6-6", "L", "16-18",
                          detail="<div>box</div>")
    assert '<details class="gx" name="box">' in html
    assert "<script>" not in html


def test_contrast_ratio_matches_wcag():
    assert field_graphic._contrast("#000000", "#ffffff") == pytest.approx(21)
    assert field_graphic._contrast("#2774ae", "#2774ae") == pytest.approx(1)


def test_drawn_field_swaps_unreadable_lettering_for_white_or_black():
    svg = field_graphic.drawn_field("62", "Hawai'i", "005737", "000000")      # black on dark green
    assert 'fill="#FFFFFF"' in svg and "HAWAI&#x27;I" in svg
    svg = field_graphic.drawn_field("130", "Michigan", "00274c", "ffcb05")    # readable as is
    assert 'fill="#ffcb05"' in svg


def test_drawn_field_falls_back_on_bad_colors():
    svg = field_graphic.drawn_field("x", "Nowhere", "not-a-color", "")
    assert 'fill="#003B5C"' in svg


def test_photo_field_reads_the_svg_and_its_credit(tmp_path):
    assert field_graphic.photo_field("130", tmp_path) is None
    (tmp_path / "130.svg").write_text("<svg>field</svg>")
    (tmp_path / "130.json").write_text(json.dumps({"source": {"author": "A. Person", "license": "CC BY 4.0"}}))
    assert field_graphic.photo_field("130", tmp_path) == ("<svg>field</svg>", "Photo: A. Person, CC BY 4.0")


def test_photo_field_has_no_credit_when_the_photo_carries_none(tmp_path):
    (tmp_path / "7.svg").write_text("<svg/>")
    assert field_graphic.photo_field("7", tmp_path) == ("<svg/>", "")
