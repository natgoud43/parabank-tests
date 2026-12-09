from helpers import parse_balance
import pytest

@pytest.mark.parametrize("text, expected",[
    ("$515.50", 515.5),
    ("-$7.50", -7.5),
    ("$1,234.00", 1234)
])
def test_parse_balance(text, expected):
    assert parse_balance(text) == pytest.approx(expected)

def test_parse_balance_rejects_text():
    with pytest.raises(ValueError):
        parse_balance("abc")