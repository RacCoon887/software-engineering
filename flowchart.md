# Блок-схема алгоритму (ISO 5807, Mermaid)

```mermaid
flowchart TD
    A(["Початок: luhn_valid"]) --> B{"isinstance(number, str)?"}
    B -- Ні --> R1(["Повернути False"])
    B -- Так --> C["digits = []"]
    C --> D{"Наступний символ ch у number?"}
    D -- Так --> E{"ch == ' '?"}
    E -- Так --> D
    E -- Ні --> F{"ch.isdigit()?"}
    F -- Ні --> R2(["Повернути False"])
    F -- Так --> G["digits.append(int(ch))"]
    G --> D
    D -- Ні --> H{"len(digits) < 2?"}
    H -- Так --> R3(["Повернути False"])
    H -- Ні --> I["total = 0; double = False; i = len(digits) - 1"]
    I --> J{"i >= 0?"}
    J -- Так --> K["d = digits[i]"]
    K --> L{"double?"}
    L -- Так --> M["d = d * 2"]
    M --> N{"d > 9?"}
    N -- Так --> O["d = d - 9"]
    O --> P["total += d; double = not double; i -= 1"]
    N -- Ні --> P
    L -- Ні --> P
    P --> J
    J -- Ні --> Q{"total % 10 == 0?"}
    Q -- Так --> R4(["Повернути True"])
    Q -- Ні --> R5(["Повернути False"])

   ## Відповідність умов блокам-ромбам

| Ромб                            | Умова в коді (`algo.py`)                  |
| :---                            | :---                                      |
| `isinstance(number, str)?`      | `if not isinstance(number, str):`         |
| `Наступний символ ch у number?` | `for ch in number:`                       |
| `ch == ' '?`                    | `if ch == " ":`                           | 
| `ch.isdigit()?`                 | `if not ch.isdigit():`                    |
| `len(digits) < 2?`              | `if len(digits) < 2:`                     |
| `i >= 0?`                       | `for i in range(len(digits) - 1, -1, -1):`|
| `double?`                       | `if double:`                              |
| `d > 9?`                        | `if d > 9:`                               |
| `total % 10 == 0?`              | `return total % 10 == 0`                  |