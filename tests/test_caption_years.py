from studio.make_video import display_tokens


def shown(text):
    return [t for t, _, _, num in display_tokens(text.split()) if num]


def test_spoken_years_become_years():
    assert shown("Ocarina of Time, from nineteen ninety eight.") == ["1998."]
    assert shown("back in twenty thirteen") == ["2013"]
    assert shown("released in twenty twenty six") == ["2026"]
    assert shown("two thousand thirteen") == ["2013"]


def test_ordinary_numbers_unchanged():
    assert shown("fifty two hours") == ["52"]
    assert shown("eighty seven") == ["87"]
    assert shown("one hundred twenty") == ["120"]
    assert shown("ninety eight percent") == ["98%"]
    assert shown("three hundred nine million") == ["309 million"]
    assert shown("number one") == []


def test_a_code_read_digit_by_digit_is_shown_as_the_code():
    """Dec 25: a garage door code read as "five two seven zero" was added up and captioned "CODE 14"."""
    assert shown("Step two: south side door, code five two seven zero.") == ["5270."]
    assert shown("Read the message from Unknown: code nine two six six five.") == ["92665."]
    assert shown("The code is one zero one zero, then go in.") == ["1010,"]
    assert shown("Twenty five cars in fifty two spots") == ["25", "52"]  # real numbers still add up
    assert shown("One point eight four billion") == ["1.84 billion"]
