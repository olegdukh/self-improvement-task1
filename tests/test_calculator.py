from calculator import add, divide, multiply, subtract


def test_add():
    assert add(3, 2) == 5


def test_subtract():
    assert subtract(3, 2) == 1


def test_multiply():
    assert multiply(3, 2) == 6


def test_divide():
    assert divide(6, 2) == 3


def test_divide_by_zero():
    try:
        divide(1, 0)
    except ValueError:
        assert True
    else:
        assert False
