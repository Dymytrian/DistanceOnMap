import tkinter as tk  # Підключаємо бібліотеку Tkinter для створення графічного інтерфейсу.
from geopy.distance import geodesic  # Імпортуємо geodesic для точного розрахунку відстані між координатами.

INVALID_INPUT_MSG = "Невірний формат вводу даних, введіть коректні дані цифри!"


def parse_float(raw: str) -> float:
    """Перетворює рядок у число; при помилці повертає зрозуміле українське повідомлення."""
    try:
        return float(raw)
    except ValueError:
        raise ValueError(INVALID_INPUT_MSG) from None


def dms_to_decimal(degrees: float, minutes: float = 0, seconds: float = 0) -> float:
    """Перетворює градуси-хвилини-секунди у десяткові градуси."""  # Докстрінг пояснює призначення функції.
    return degrees + minutes / 60 + seconds / 3600  # Формула переводу у десяткові градуси.


def parse_coord(raw: str, mode: str) -> float:
    """Парсить координату залежно від вибраного режиму (Decimal або DMS)."""  # Докстрінг пояснює функцію.
    if mode == "Decimal":  # Якщо вибрано режим Decimal.
        return parse_float(raw)  # Перетворюємо рядок у число з плаваючою крапкою.
    elif mode == "DMS":  # Якщо вибрано режим DMS.
        parts = raw.split()  # Розділяємо рядок на частини за пробілами.
        if len(parts) not in (2, 3):  # Перевіряємо, чи є 2 або 3 частини.
            raise ValueError("Для DMS введіть: градуси хвилини [секунди]")  # Якщо формат неправильний → помилка.
        d = parse_float(parts[0])  # Зчитуємо градуси.
        m = parse_float(parts[1])  # Зчитуємо хвилини.
        s = parse_float(parts[2]) if len(parts) == 3 else 0  # Якщо є третя частина → секунди, інакше 0.
        return dms_to_decimal(d, m, s)  # Конвертуємо у десяткові градуси.
    else:
        raise ValueError("Невідомий формат вводу.")  # Якщо режим невідомий → помилка.


def calculate_distance() -> None:  # Оголошуємо функцію, яка запускається після натискання кнопки "Розрахувати".
    """Обчислює відстань між двома точками за координатами."""  # Короткий опис призначення функції.
    clear_messages()  # Перед новим розрахунком очищаємо старий результат і старі помилки.

    raw_lat1 = entry_lat1.get().strip()  # Зчитуємо широту точки A як текст і прибираємо зайві пробіли.
    raw_lon1 = entry_lon1.get().strip()  # Зчитуємо довготу точки A.
    raw_lat2 = entry_lat2.get().strip()  # Зчитуємо широту точки B.
    raw_lon2 = entry_lon2.get().strip()  # Зчитуємо довготу точки B.

    mode = format_var.get()  # Отримуємо вибраний формат (Decimal або DMS).

    try:  # Починаємо блок, де пробуємо перетворити введений текст у числа.
        lat1 = parse_coord(raw_lat1, mode)  # Парсимо широту точки A.
        lon1 = parse_coord(raw_lon1, mode)  # Парсимо довготу точки A.
        lat2 = parse_coord(raw_lat2, mode)  # Парсимо широту точки B.
        lon2 = parse_coord(raw_lon2, mode)  # Парсимо довготу точки B.
    except ValueError as error:  # Якщо хоча б одне поле некоректне.
        error_label.config(text=f"Помилка: {error}")  # Показуємо повідомлення про помилку червоним.
        return  # Завершуємо функцію.

    try:  # Окремий блок для перевірки діапазонів.
        if not (-90 <= lat1 <= 90 and -90 <= lat2 <= 90):  # Перевіряємо широти.
            raise ValueError("Широта повинна бути в межах від -90 до 90.")
        if not (-180 <= lon1 <= 180 and -180 <= lon2 <= 180):  # Перевіряємо довготи.
            raise ValueError("Довгота повинна бути в межах від -180 до 180.")

        distance_km = geodesic((lat1, lon1), (lat2, lon2)).km  # Обчислюємо відстань у кілометрах.
        result_value_label.config(text=f"{distance_km:.2f}")  # Виводимо результат з точністю до 2 знаків.
    except ValueError as error:  # Якщо помилка діапазону.
        error_label.config(text=f"Помилка: {error}")  # Виводимо повідомлення про помилку.


def clear_messages() -> None:  # Оголошуємо функцію для очищення текстових повідомлень.
    """Очищає текст помилки та результату."""  # Докстрінг із поясненням.
    error_label.config(text="")  # Прибираємо текст помилки.
    result_value_label.config(text="")  # Прибираємо текст результату.


def clear_all() -> None:  # Оголошуємо функцію для повного очищення форми.
    """Очищає поля вводу і всі повідомлення."""  # Докстрінг із поясненням.
    entry_lat1.delete(0, tk.END)  # Очищаємо поле широти точки A.
    entry_lon1.delete(0, tk.END)  # Очищаємо поле довготи точки A.
    entry_lat2.delete(0, tk.END)  # Очищаємо поле широти точки B.
    entry_lon2.delete(0, tk.END)  # Очищаємо поле довготи точки B.
    clear_messages()  # Очищаємо повідомлення.


root = tk.Tk()  # Створюємо головне вікно застосунку.
root.title("Відстань між точками")  # Встановлюємо заголовок вікна.
root.resizable(False, False)  # Забороняємо зміну розміру вікна.

frame = tk.Frame(root, padx=12, pady=12)  # Створюємо контейнер із відступами.
frame.pack()  # Розміщуємо контейнер у головному вікні.

format_var = tk.StringVar(value="Decimal")  # Змінна для збереження вибраного формату.
tk.Label(frame, text="Формат вводу:").grid(row=0, column=0, sticky="w")  # Підпис для селектора формату.
tk.OptionMenu(frame, format_var, "Decimal", "DMS").grid(row=0, column=1, sticky="w")  # Селектор формату.

tk.Label(frame, text="Широта точки A:").grid(row=1, column=0, sticky="w")  # Підпис широти A.
entry_lat1 = tk.Entry(frame, width=25)  # Поле вводу широти A.
entry_lat1.grid(row=1, column=1, pady=4)  # Розміщуємо поле у сітці.

tk.Label(frame, text="Довгота точки A:").grid(row=2, column=0, sticky="w")  # Підпис довготи A.
entry_lon1 = tk.Entry(frame, width=25)  # Поле вводу довготи A.
entry_lon1.grid(row=2, column=1, pady=4)  # Розміщуємо поле у сітці.

tk.Label(frame, text="Широта точки B:").grid(row=3, column=0, sticky="w")  # Підпис широти B.
entry_lat2 = tk.Entry(frame, width=25)  # Поле вводу широти B.
entry_lat2.grid(row=3, column=1, pady=4)  # Розміщуємо поле у сітці.

tk.Label(frame, text="Довгота точки B:").grid(row=4, column=0, sticky="w")  # Підпис довготи B.
entry_lon2 = tk.Entry(frame, width=25)  # Поле вводу довготи B.
entry_lon2.grid(row=4, column=1, pady=4)  # Розміщуємо поле у сітці.

buttons_frame = tk.Frame(frame)  # Створюємо контейнер для кнопок.
buttons_frame.grid(row=5, column=0, columnspan=2, pady=8)  # Розміщуємо контейнер кнопок.

tk.Button(buttons_frame, text="Розрахувати", command=calculate_distance).pack(  # Створюємо кнопку запуску обчислення.
    side="left", padx=4  # Розміщуємо кнопку зліва та додаємо горизонтальний відступ.
)  # Завершуємо налаштування і пакування кнопки "Розрахувати".

tk.Button(buttons_frame, text="Очистити", command=clear_all).pack(  # Створюємо кнопку очищення полів і повідомлень.
    side="left", padx=4  # Розміщуємо кнопку зліва від наступної кнопки з відступом.
)  # Завершуємо налаштування і пакування кнопки "Очистити".

tk.Label(frame, text="Відстань (км):").grid(row=6, column=0, sticky="w", pady=(6, 0))  # Додаємо підпис секції результату.
result_value_label = tk.Label(frame, text="", fg="blue", font=("Arial", 12, "bold"))  # Створюємо мітку для числового результату синім кольором.
result_value_label.grid(row=6, column=1, sticky="w", pady=(6, 0))  # Розміщуємо мітку результату в сітці.

error_label = tk.Label(frame, text="", fg="red", wraplength=340, justify="left")  # Створюємо мітку для повідомлень про помилки червоним кольором.
error_label.grid(row=7, column=0, columnspan=2, sticky="w", pady=(8, 0))  # Розміщуємо мітку помилки під результатом.

root.mainloop()  # Запускаємо головний цикл подій Tkinter, щоб вікно залишалось відкритим і реагувало на дії користувача.