from rules import get_equipment_status, check_weight_limit, format_daily_price


def test_status():
    assert get_equipment_status(True) == "Исправно"
    assert get_equipment_status(False) == "На ремонте"


def test_weight_boundary():
    assert check_weight_limit(1500, 1500)
    assert not check_weight_limit(1501, 1500)
    assert not check_weight_limit(0, 1500)


def test_daily_price():
    assert format_daily_price(500) == "500 руб. / день"
