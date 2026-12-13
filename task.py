def negate(lit: str) -> str:
    """Возвращает противоположный литерал: 'A' -> '-A', '-A' -> 'A'."""
    return lit[1:] if lit.startswith('-') else '-' + lit


def is_valid_resolvent(c1: set, c2: set, res: set) -> tuple[bool, str]:
    """Проверяет, является ли res корректной резольвентой c1 и c2."""
    # Ищем все контрарные пары (x в c1 и -x в c2)
    complementary = [lit for lit in c1 if negate(lit) in c2]

    if len(complementary) == 0:
        return False, "нет противоположных литералов для сокращения"
    if len(complementary) > 1:
        return False, "сокращается больше одной пары литералов (получится тавтология)"

    pivot = complementary[0]
    expected_res = (c1 - {pivot}) | (c2 - {negate(pivot)})

    if res != expected_res:
        return False, f"ожидалось {sorted(expected_res) or '[]'}, получено {sorted(res) or '[]'}"

    return True, "ОК"


def verify_resolution(cnf: list[set], steps: list[tuple[int, int, set]]):
    """Проверяет всю последовательность шагов и выносит вердикт."""
    # База доказанных дизъюнктов (индексация с 1 для удобства)
    clauses = [None] + [set(c) for c in cnf]
    all_steps_ok = True

    print("Исходная КНФ:")
    for idx, c in enumerate(cnf, 1):
        print(f"  {idx}. {sorted(c)}")

    print("\nПроверка шагов:")
    for step_num, (p1, p2, res) in enumerate(steps, 1):
        current_idx = len(clauses)
        res_str = str(sorted(res)) if res else "[] (пустой дизъюнкт)"

        # Проверка корректности номеров родителей
        if not (1 <= p1 < current_idx and 1 <= p2 < current_idx):
            print(f"  Шаг {step_num} -> {current_idx}. {res_str} (родители {p1}, {p2}): ОШИБКА (неверный номер родителя)")
            all_steps_ok = False
            clauses.append(set(res))
            continue

        ok, msg = is_valid_resolvent(clauses[p1], clauses[p2], res)
        status = "ОК" if ok else f"ОШИБКА ({msg})"
        if not ok:
            all_steps_ok = False

        print(f"  Шаг {step_num} -> {current_idx}. {res_str} (родители {p1}, {p2}): {status}")
        clauses.append(set(res))

    # Итоговый вердикт
    print("\nИТОГОВЫЙ ВЕРДИКТ:")
    if not steps:
        print("  НЕВЕРНО: не сделано ни одного шага.")
    elif not all_steps_ok:
        print("  НЕВЕРНО: в шагах вывода есть логические ошибки.")
    elif clauses[-1] != set():
        print("  НЕВЕРНО: последний дизъюнкт не является пустым.")
    else:
        print("  ВЕРНО: пустой дизъюнкт корректно выведен!")
    print("-" * 55)


# ==========================================
# ТЕСТ 1: Вывод из первого пункта задачи
# КНФ: (A v B) ^ (-A v C) ^ (-B v C) ^ (-C)
# ==========================================
cnf_task1 = [
    {'A', 'B'},    # 1
    {'-A', 'C'},   # 2
    {'-B', 'C'},   # 3
    {'-C'}         # 4
]

valid_steps = [
    (2, 4, {'-A'}),  # 5: из (-A v C) и (-C) -> (-A)
    (3, 4, {'-B'}),  # 6: из (-B v C) и (-C) -> (-B)
    (1, 5, {'B'}),   # 7: из (A v B) и (-A) -> (B)
    (6, 7, set())    # 8: из (-B) и (B) -> пустой дизъюнкт
]

print("=== ТЕСТ 1: Корректный вывод ===")
verify_resolution(cnf_task1, valid_steps)


# ==========================================
# ТЕСТ 2: Заведомо неверный шаг
# ==========================================
invalid_steps = [
    (2, 4, {'-A'}),  # 5: верно
    (3, 4, {'B'}),   # 6: ОШИБКА! Должно быть {'-B'}, а не {'B'}
    (1, 5, {'B'}),   # 7: верно
    (6, 7, set())    # 8: ОШИБКА! Нельзя сократить {'B'} и {'B'}
]

print("=== ТЕСТ 2: Вывод с ошибкой ===")
verify_resolution(cnf_task1, invalid_steps)
