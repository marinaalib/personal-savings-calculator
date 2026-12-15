import json
import math
import os


DATA_FILE = "savings_goals.json"


def get_positive_float(prompt, allow_zero=False):
	"""Безопасно запрашивает у пользователя положительное число (или 0, если разрешено)."""
	while True:
		raw_value = input(prompt).strip().replace(",", ".")
		try:
			number = float(raw_value)
			if math.isnan(number) or math.isinf(number):
				print("Ошибка: введите обычное число.")
				continue
			if allow_zero and number < 0:
				print("Ошибка: число не может быть отрицательным.")
				continue
			if not allow_zero and number <= 0:
				print("Ошибка: число должно быть больше нуля.")
				continue
			return number
		except ValueError:
			print("Ошибка: введите число (например, 50000 или 1500.5).")


def get_non_empty_text(prompt):
	"""Запрашивает непустую строку (например, название цели)."""
	while True:
		text = input(prompt).strip()
		if text:
			return text
		print("Ошибка: поле не может быть пустым.")


def create_goal(goals):
	"""Создаёт новую цель накопления и добавляет её в список целей."""
	print("\n--- Новая цель накопления ---")
	name = get_non_empty_text("Название цели: ")
	target = get_positive_float("Сколько всего нужно накопить: ")
	saved = get_positive_float("Сколько уже отложено (0, если ещё ничего): ", allow_zero=True)
	monthly_plan = get_positive_float("Сколько планируете откладывать в месяц (0, если пока не уверены): ", allow_zero=True)

	goal = {
		"name": name,
		"target": target,
		"saved": saved,
		"monthly_plan": monthly_plan,
	}
	goals.append(goal)
	print(f"Цель '{name}' добавлена!")


def calculate_goal_stats(goal):
	"""Считает остаток суммы, процент выполнения и примерное число месяцев до цели."""
	target = goal["target"]
	saved = goal["saved"]
	monthly_plan = goal["monthly_plan"]

	remaining = max(0.0, target - saved)
	if target > 0:
		progress_pct = min(100.0, (saved / target) * 100.0)
	else:
		progress_pct = 100.0

	if remaining == 0:
		months_left = 0
	elif monthly_plan > 0:
		months_left = math.ceil(remaining / monthly_plan)
	else:
		months_left = None

	return remaining, progress_pct, months_left


def print_goal_details(index, goal):
	"""Красиво выводит информацию об одной цели."""
	remaining, progress_pct, months_left = calculate_goal_stats(goal)
	print(f"\n[{index}] {goal['name']}")
	print(f"    Накоплено: {goal['saved']:.2f} из {goal['target']:.2f} ({progress_pct:.1f}%)")
	print(f"    Осталось накопить: {remaining:.2f}")

	if remaining == 0:
		print("    Статус: Цель достигнута!")
	elif months_left is not None:
		print(f"    При взносе {goal['monthly_plan']:.2f}/мес осталось примерно: {months_left} мес.")
	else:
		print("    Срок не рассчитан: укажите ежемесячный взнос больше 0.")


def select_goal(goals):
	"""Показывает список целей и возвращает выбранный словарь цели или None."""
	if not goals:
		print("\nСписок целей пока пуст.")
		return None

	print("\nВыберите цель:")
	for i, goal in enumerate(goals, start=1):
		print(f"{i}. {goal['name']} ({goal['saved']:.2f} / {goal['target']:.2f})")

	while True:
		choice = input("Введите номер цели (или 0 для отмены): ").strip()
		if choice == "0":
			return None
		try:
			idx = int(choice)
			if 1 <= idx <= len(goals):
				return goals[idx - 1]
			print(f"Ошибка: выберите число от 1 до {len(goals)} (или 0).")
		except ValueError:
			print("Ошибка: введите целое число.")


def update_balance(goals):
	"""Позволяет пополнить цель или снять с неё часть средств."""
	goal = select_goal(goals)
	if goal is None:
		return

	print(f"\nВыбрана цель: '{goal['name']}' (сейчас накоплено: {goal['saved']:.2f})")
	print("1. Пополнить")
	print("2. Снять сумму")

	while True:
		action = input("Выберите действие (1 или 2): ").strip()
		if action in ("1", "2"):
			break
		print("Ошибка: введите 1 или 2.")

	amount = get_positive_float("Введите сумму: ")

	if action == "1":
		goal["saved"] += amount
		print(f"Баланс пополнен на {amount:.2f}. Теперь накоплено: {goal['saved']:.2f}.")
	else:
		if amount > goal["saved"]:
			print(f"Ошибка: нельзя снять больше, чем накоплено ({goal['saved']:.2f}).")
			return
		goal["saved"] -= amount
		print(f"Снято {amount:.2f}. Теперь накоплено: {goal['saved']:.2f}.")


def view_all_goals(goals):
	"""Выводит все цели и общую сумму накоплений."""
	if not goals:
		print("\nПока нет ни одной цели.")
		return

	print("\n=== Все цели накопления ===")
	total_saved = 0.0
	total_target = 0.0

	for i, goal in enumerate(goals, start=1):
		print_goal_details(i, goal)
		total_saved += goal["saved"]
		total_target += goal["target"]

	print("\n--- Итого по всем целям ---")
	print(f"Всего накоплено: {total_saved:.2f} из {total_target:.2f}")


def delete_goal(goals):
	"""Удаляет выбранную цель из списка."""
	goal = select_goal(goals)
	if goal is None:
		return
	goals.remove(goal)
	print(f"Цель '{goal['name']}' удалена.")


def save_goals(goals, filename=DATA_FILE):
	"""Сохраняет список целей в JSON-файл."""
	try:
		with open(filename, "w", encoding="utf-8") as file:
			json.dump(goals, file, ensure_ascii=False, indent=2)
		print(f"Данные сохранены в файл '{filename}'.")
	except OSError as error:
		print(f"Ошибка при сохранении файла: {error}")


def load_goals(filename=DATA_FILE):
	"""Загружает цели из JSON-файла, если он существует."""
	if not os.path.exists(filename):
		return []
	try:
		with open(filename, "r", encoding="utf-8") as file:
			data = json.load(file)
		if isinstance(data, list):
			return data
		print("Предупреждение: неверный формат файла данных, начат пустой список.")
		return []
	except (OSError, json.JSONDecodeError):
		print("Предупреждение: не удалось прочитать файл данных, начат пустой список.")
		return []


def show_menu():
	"""Печатает главное меню программы."""
	print("\n==============================")
	print("  PERSONAL SAVINGS CALCULATOR")
	print("==============================")
	print("1. Создать новую цель")
	print("2. Пополнить или снять средства")
	print("3. Посмотреть все цели и прогресс")
	print("4. Удалить цель")
	print("5. Сохранить в файл")
	print("0. Выход")


def main():
	"""Главный цикл программы."""
	goals = load_goals()
	if goals:
		print(f"Загружено целей из файла: {len(goals)}")

	while True:
		show_menu()
		choice = input("Ваш выбор: ").strip()

		if choice == "1":
			create_goal(goals)
		elif choice == "2":
			update_balance(goals)
		elif choice == "3":
			view_all_goals(goals)
		elif choice == "4":
			delete_goal(goals)
		elif choice == "5":
			save_goals(goals)
		elif choice == "0":
			save_goals(goals)
			print("До встречи! Копи разумно.")
			break
		else:
			print("Ошибка: выберите пункт меню от 0 до 5.")


if __name__ == "__main__":
	main()
