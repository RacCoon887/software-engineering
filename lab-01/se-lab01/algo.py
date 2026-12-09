def luhn_valid(number: str) -> bool:
    """Проверяет номер по алгоритму Луна (US Patent 2950048, 1960).
    Допускаются пробелы между группами цифр.
    """
    if not isinstance(number, str):
        return False

    digits = []
    for ch in number:
        if ch == " ":
            continue
        if not ch.isdigit():
            return False
        digits.append(int(ch))

    if len(digits) < 2:
        return False

    total = 0
    double = False

    for i in range(len(digits) - 1, -1, -1):
        d = digits[i]
        if double:
            d = d * 2
            if d > 9:
                d = d - 9
        total = total + d
        double = not double

    return total % 10 == 0


def luhn_valid_counted(number: str) -> tuple[bool, int]:
    """То же самое, что luhn_valid, но дополнительно считает шаги циклов
    для замеров по требованию R5.
    """
    steps = 0

    if not isinstance(number, str):
        return False, steps

    digits = []
    for ch in number:
        steps += 1
        if ch == " ":
            continue
        if not ch.isdigit():
            return False, steps
        digits.append(int(ch))

    if len(digits) < 2:
        return False, steps

    total = 0
    double = False

    for i in range(len(digits) - 1, -1, -1):
        steps += 1
        d = digits[i]
        if double:
            d = d * 2
            if d > 9:
                d = d - 9
        total = total + d
        double = not double

    return total % 10 == 0, steps


def run_tests() -> None:
    tests = [
        # Контрольный пример из варианта
        ("7992 7398 713", True),
        # Обычные валидные номера (в т.ч. 8, 16, 19 цифр)
        ("79927398713", True),
        ("49927398716", True),
        ("4532 0151 1283 0366", True),       # 16 цифр
        ("4916 1234 5678 9123 451", True),  # 19 цифр (валидный по Луну)
        ("7992 7398 714", False),
        ("4532 0151 1283 0367", False),
        # Граничные случаи
        ("00", True),
        ("01", False),
        ("18", True),
        ("99", False),
        ("  7992   7398   713  ", True),
        # Недопустимый вход
        ("", False),
        ("   ", False),
        ("7", False),
        ("7992-7398-713", False),
        ("7992abcd713", False),
    ]

    for idx, (inp, expected) in enumerate(tests, start=1):
        actual = luhn_valid(inp)
        assert actual == expected, f"Тест {idx} упал для {inp!r}: ожидалось {expected}, получено {actual}"

    # Отдельный замер шагов на длинах 8, 16 и 19 цифр
    s8 = "79927398"        # 8 цифр
    s16 = "4532015112830366"  # 16 цифр
    s19 = "4532015112830366123"  # 19 цифр
    for label, sample in [("8 цифр", s8), ("16 цифр", s16), ("19 цифр", s19)]:
        res, steps = luhn_valid_counted(sample)
        print(f"{label} ({len(sample)} символов): valid={res}, steps={steps}")

    print("Все тесты пройдены успешно!")


if __name__ == "__main__":
    run_tests()