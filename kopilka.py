# kopilka.py — консольное приложение "Копилка"
# Все пункты задания: 1.1–1.5 + удаление, общий прогресс,
# уведомления о процентах, напоминания и прогноз даты завершения.

from datetime import datetime, timedelta

# --- 1.5: список категорий для организации целей ---
CATEGORIES = ["Общее", "Работа", "Здоровье", "Отпуск", "Техника", "Образование"]

# пороги для уведомлений о прогрессе
MILESTONES = (25, 50, 75, 100)

STATUSES = ("активна", "выполнена", "заморожена")


class Goal:
    """1.1: Цель накопления: название, итоговая сумма, баланс, категория, статус."""

    def __init__(self, name: str, target_amount: float,
                 category: str = "Общее", deadline: datetime | None = None):
        self.name = name                    # название цели
        self.target_amount = float(target_amount)  # итоговая сумма
        self.balance = 0.0                  # текущий баланс
        self.category = category            # категория
        self.status = "активна"             # статус
        self.deadline = deadline            # дата завершения (для напоминаний)
        self.history: list[tuple[datetime, float]] = []  # история пополнений
        self.reached_milestones: set[int] = set()        # уже показанные пороги

    # --- 1.2: изменение баланса ---

    def add_money(self, amount: float) -> str:
        """Пополнить копилку. Возвращает текст уведомления о прогрессе."""
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        if self.balance + amount > self.target_amount:
            max_add = self.target_amount - self.balance
            raise ValueError(
                f"Превышение итоговой суммы. Можно внести не больше {max_add:.2f}"
            )
        self.balance += amount
        self.history.append((datetime.now(), amount))
        self.history.sort(key=lambda item: item[0])

        # после достижения цели (баланс >= итоговая сумма) статус — "выполнена"
        if self.balance >= self.target_amount:
            self.status = "выполнена"
            return f"Цель «{self.name}» выполнена! Поздравляю!"

        # уведомление о достижении определённого процента накоплений
        percent = self.progress()
        for m in MILESTONES:
            if percent >= m and m not in self.reached_milestones:
                self.reached_milestones.add(m)
                return f"Отлично! Достигнут порог {m}% по цели «{self.name}»"
        return ""

    def withdraw_money(self, amount: float) -> None:
        """Уменьшить баланс (снять накопления)."""
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if amount > self.balance:
            raise ValueError(f"Недостаточно средств: на балансе {self.balance:.2f}")
        self.balance -= amount
        if self.status == "выполнена":
            self.status = "активна"

    # --- 1.3: просмотр прогресса ---

    def progress(self) -> float:
        """Процент выполнения цели от 0 до 100."""
        if self.target_amount == 0:
            return 100.0
        return round(min(self.balance / self.target_amount * 100, 100.0), 1)

    # --- 1.4: изменение статуса ---

    def set_status(self, status: str) -> None:
        if status not in STATUSES:
            raise ValueError(f"Допустимые статусы: {', '.join(STATUSES)}")
        self.status = status

    # --- напоминания ---

    def days_left(self) -> int | None:
        if self.deadline is None:
            return None
        return (self.deadline - datetime.now()).days

    def reminder_text(self) -> str | None:
        """Текст напоминания по сроку цели, если он задан."""
        days = self.days_left()
        if days is None:
            return None
        if days < 0:
            return f"Срок по цели «{self.name}» истёк {abs(days)} дн. назад!"
        if days <= 7:
            return f"Осталось {days} дн. до срока по цели «{self.name}»!"
        return f"До срока по цели «{self.name}» — {days} дн."

    # --- прогноз даты завершения по прогрессу и частоте пополнений ---

    def predicted_completion(self) -> datetime | None:
        """Оценивает дату завершения по средней сумме и частоте пополнений."""
        if self.status == "выполнена" or len(self.history) < 2:
            return None
        dates = [d for d, _ in self.history]
        amounts = [a for _, a in self.history]
        total_days = (dates[-1] - dates[0]).days or 1
        avg_interval = total_days / (len(dates) - 1)   # дней между пополнениями
        avg_amount = sum(amounts) / len(amounts)       # средняя сумма пополнения
        remaining = self.target_amount - self.balance
        if avg_amount <= 0:
            return None
        days_needed = remaining / avg_amount * avg_interval
        return datetime.now() + timedelta(days=round(days_needed))

    def __str__(self) -> str:
        lines = [f"Цель: {self.name} | Категория: {self.category}",
                 f"Накоплено: {self.balance:.2f} из {self.target_amount:.2f} "
                 f"({self.progress()}%)",
                 f"Статус: {self.status}"]
        if self.deadline:
            lines.append(f"Срок: {self.deadline:%d.%m.%Y}")
        predicted = self.predicted_completion()
        if predicted:
            lines.append(f"Прогноз завершения: {predicted:%d.%m.%Y}")
        return "\n".join(lines)


goals: list[Goal] = []


# --- 1.1: добавление цели ---

def ask_amount(prompt: str) -> float | None:
    try:
        return float(input(prompt).replace(",", "."))
    except ValueError:
        print("Некорректная сумма, введите число.")
        return None


def ask_category() -> str:
    print("Категории:", ", ".join(CATEGORIES))
    cat = input(f"Категория (Enter — '{CATEGORIES[0]}'): ").strip()
    return cat if cat else CATEGORIES[0]


def add_goal() -> None:
    name = input("Название цели: ").strip()
    target = ask_amount("Итоговая сумма: ")
    if target is None or target <= 0:
        print("Сумма должна быть больше нуля.\n")
        return
    category = ask_category()
    deadline = None
    raw = input("Дата завершения ГГГГ-ММ-ДД (Enter — без срока): ").strip()
    if raw:
        try:
            deadline = datetime.strptime(raw, "%Y-%m-%d")
        except ValueError:
            print("Дата не распознана, цель создана без срока.")
    goals.append(Goal(name, target, category, deadline))
    print(f"Цель «{name}» добавлена!\n")


def show_goals() -> None:
    if not goals:
        print("Пока нет ни одной цели.\n")
        return
    for i, g in enumerate(goals, 1):
        print(f"[{i}] {g}\n" + "-" * 40)


def choose_goal() -> Goal | None:
    if not goals:
        print("Сначала добавьте хотя бы одну цель.\n")
        return None
    show_goals()
    while True:
        raw = input("Номер цели: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(goals):
            return goals[int(raw) - 1]
        print("Введите номер из списка.")


def deposit() -> None:
    goal = choose_goal()
    if goal is None:
        return
    amount = ask_amount("Сумма пополнения: ")
    if amount is None:
        return
    try:
        note = goal.add_money(amount)
        print(f"Баланс пополнен. {goal}")
        if note:
            print(note)
        print()
    except ValueError as e:
        print(f"Ошибка: {e}\n")


def withdraw() -> None:
    goal = choose_goal()
    if goal is None:
        return
    amount = ask_amount("Сумма снятия: ")
    if amount is None:
        return
    try:
        goal.withdraw_money(amount)
        print(f"Средства сняты. {goal}\n")
    except ValueError as e:
        print(f"Ошибка: {e}\n")


# --- редактирование данных цели ---

def edit_goal() -> None:
    goal = choose_goal()
    if goal is None:
        return
    print("Что изменить: 1 — название, 2 — итоговая сумма, 3 — категория, 4 — срок")
    choice = input("Пункт: ").strip()
    if choice == "1":
        goal.name = input("Новое название: ").strip() or goal.name
    elif choice == "2":
        target = ask_amount("Новая итоговая сумма: ")
        if target and target > 0:
            goal.target_amount = target
            if goal.balance >= target:
                goal.status = "выполнена"
    elif choice == "3":
        goal.category = ask_category()
    elif choice == "4":
        raw = input("Новая дата ГГГГ-ММ-ДД (Enter — убрать срок): ").strip()
        if raw:
            try:
                goal.deadline = datetime.strptime(raw, "%Y-%m-%d")
            except ValueError:
                print("Дата не распознана, срок не изменён.")
        else:
            goal.deadline = None
    else:
        print("Нет такого пункта.\n")
        return
    print(f"Изменено. {goal}\n")


# --- 1.4: изменение статуса цели ---

def change_status() -> None:
    goal = choose_goal()
    if goal is None:
        return
    print("Статусы:", ", ".join(STATUSES))
    status = input("Новый статус: ").strip()
    try:
        goal.set_status(status)
        print(f"Статус обновлён. {goal}\n")
    except ValueError as e:
        print(f"Ошибка: {e}\n")


# --- удаление цели ---

def delete_goal() -> None:
    goal = choose_goal()
    if goal is None:
        return
    confirm = input(f"Удалить цель «{goal.name}»? (да/нет): ").strip().lower()
    if confirm == "да":
        goals.remove(goal)
        print("Цель удалена.\n")
    else:
        print("Отмена.\n")


# --- подсчёт общего прогресса по всем целям ---

def total_progress() -> None:
    if not goals:
        print("Пока нет ни одной цели.\n")
        return
    total_target = sum(g.target_amount for g in goals)
    total_balance = sum(g.balance for g in goals)
    percent = total_balance / total_target * 100 if total_target else 100.0
    print(f"Общий прогресс: {total_balance:.2f} из {total_target:.2f} "
          f"({percent:.1f}%)\n")
    for g in goals:
        days = g.days_left()
        if days is not None and days <= 7:
            print(g.reminder_text())
    print()


def main() -> None:
    actions = {
        "1": add_goal,
        "2": show_goals,
        "3": deposit,
        "4": withdraw,
        "5": edit_goal,
        "6": change_status,
        "7": delete_goal,
        "8": total_progress,
    }
    while True:
        print("=== КОПИЛКА ===")
        print("1 — добавить цель")
        print("2 — показать все цели")
        print("3 — пополнить баланс цели")
        print("4 — снять с баланса цели")
        print("5 — редактировать цель")
        print("6 — изменить статус цели")
        print("7 — удалить цель")
        print("8 — общий прогресс и напоминания")
        print("0 — выход")
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            print("До встречи!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Нет такого пункта, попробуйте снова.\n")


if __name__ == "__main__":
    main()
