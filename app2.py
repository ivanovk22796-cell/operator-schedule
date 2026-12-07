import streamlit as st
import random
# 1. Настройка страницы (должна идти строго первой в коде)
st.set_page_config(page_title="Распределение смены", page_icon="📊", layout="wide")

# 2. ВАША ОРИГИНАЛЬНАЯ БАЗА ДАННЫХ
employees = {
    1: {"name": "Ефимов А.", "role": "оператор", "wants_with": None, "does_not_want_with": None},
    2: {"name": "Богатенков В.", "role": "старший", "wants_with": None, "does_not_want_with": None},
    3: {"name": "Герр В.", "role": "старший", "wants_with": [4, 12], "does_not_want_with": [11, 13, 15]},
    4: {"name": "Герр Н.", "role": "старший", "wants_with": [3, 12], "does_not_want_with": [9, 11, 13, 14]},
    5: {"name": "Загуменнов Д.", "role": "оператор", "wants_with": 17, "does_not_want_with": [7, 13]},
    6: {"name": "Исмаилова А.", "role": "оператор", "wants_with": 17, "does_not_want_with": [5, 13, 14]},
    7: {"name": "Кестер А.", "role": "старший", "wants_with": None, "does_not_want_with": None},
    8: {"name": "Пашков Б.", "role": "старший", "wants_with": [1, 2], "does_not_want_with": [7, 10]},
    9: {"name": "Пегова О.", "role": "старший", "wants_with": [1, 2, 3, 6, 8, 12, 13, 14], "does_not_want_with": [4, 11, 14]},
    10: {"name": "Петров Д.", "role": "оператор", "wants_with": None, "does_not_want_with": [4]},
    11: {"name": "Попов В.", "role": "старший", "wants_with": [1, 2, 8, 15], "does_not_want_with": [3, 4, 10, 12]},
    12: {"name": "Романкин П.", "role": "старший", "wants_with": [3, 4], "does_not_want_with": None},
    13: {"name": "Соколова Ю.", "role": "старший", "wants_with": [1, 2, 5, 8, 9, 16], "does_not_want_with": [11, 14]},
    14: {"name": "Царегородцева Е.", "role": "оператор", "wants_with": [3, 4, 12], "does_not_want_with": None},
    15: {"name": "Чернов Г.", "role": "старший", "wants_with": None, "does_not_want_with": [3, 4, 12, 13, 14]},
    16: {"name": "Чубаров С.", "role": "оператор", "wants_with": [1, 2, 5, 8, 9, 15], "does_not_want_with": [7, 10, 11, 13]}
}

LINE_PRIORITIES = {1: 50, 2: 40, 3: 30, 4: 20, 5: 10}

# 3. ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ ДЛЯ ПРОВЕРКИ СВЯЗЕЙ
def check_relation(relation_value, target_id):
    if relation_value is None:
        return False
    try:
        if isinstance(relation_value, list):
            return target_id in relation_value
        return relation_value == target_id
    except:
        return False

# 4. ВИЗУАЛЬНЫЙ ИНТЕРФЕЙС САЙТА
st.title("📊 Автоматическое распределение операторов")
st.markdown("Настройте параметры дня в левой панели и нажмите кнопку рассчитать.")

st.sidebar.header("⚙️ Настройки на сегодня")

# Списки для выпадающих меню
employee_names_list = [info["name"] for uid, info in employees.items()]
name_to_id = {info["name"]: uid for uid, info in employees.items()}

# Выбор отсутствующих сотрудников
absent_names = st.sidebar.multiselect(
    "🏥 Отсутствуют (Отпуск/Больничный):",
    options=employee_names_list,
    default=[]
)
ABSENT_EMPLOYEES = [name_to_id[name] for name in absent_names]

# ДОБАВЛЕНИЕ ПРИВЛЕЧЕННЫХ СОТРУДНИКОВ (Можно вводить через запятую)
st.sidebar.subheader("➕ Привлеченные сотрудники")
external_workers_input = st.sidebar.text_input(
    "ФИО сотрудников с другого участка (через запятую):",
    value="",
    placeholder="Например: Сидоров А., Кузнецов И."
).strip()

# Если поле не пустое, разбиваем по запятым и регистрируем в системе
if external_workers_input:
    names = [name.strip() for name in external_workers_input.split(",") if name.strip()]
    for idx, name in enumerate(names):
        ext_id = 900 + idx
        employees[ext_id] = {
            "name": f"{name} (Внеш.)",
            "role": "оператор",
            "wants_with": None,
            "does_not_want_with": None
        }
        if f"{name} (Внеш.)" not in employee_names_list:
            employee_names_list.append(f"{name} (Внеш.)")
            name_to_id[f"{name} (Внеш.)"] = ext_id

# Динамическое добавление новых запретов (антипатий) на сайте
st.sidebar.subheader("🚫 Дополнительные запреты")
if "conflicts" not in st.session_state:
    st.session_state.conflicts = []

if st.sidebar.button("➕ Добавить запрет совместной работы"):
    st.session_state.conflicts.append({"emp1": employee_names_list, "emp2": employee_names_list})

site_conflicts = []
for idx in range(len(st.session_state.conflicts)):
    st.sidebar.markdown(f"**Запрет №{idx+1}**")
    col1, col2 = st.sidebar.columns(2)
    with col1:
        emp1 = st.selectbox(f"Сотрудник А (пара {idx})", options=employee_names_list, key=f"conf_a_{idx}", label_visibility="collapsed")
    with col2:
        emp2 = st.selectbox(f"Не хочет с Б (пара {idx})", options=employee_names_list, key=f"conf_b_{idx}", label_visibility="collapsed")
    if emp1 != emp2:
        site_conflicts.append((name_to_id[emp1], name_to_id[emp2]))

if st.session_state.conflicts and st.sidebar.button("🗑️ Очистить созданные запреты"):
    st.session_state.conflicts = []
    st.rerun()

# ==============================================================================
# НАСТРОЙКА НАЗВАНИЙ И ПОТРЕБНОСТИ НА ЛИНИЯХ
# ==============================================================================
# 📝 ВПИШИТЕ СЮДА ВАШИ НОВЫЕ НАЗВАНИЯ ЛИНИЙ В КАВЫЧКАХ:
LINE_NAMES = {
    1: "Линия 2-1",
    2: "Линия 2-2",
    3: "Линия 2-3",
    4: "Линия 4-3",
    5: "Линия 4-4"
}

st.sidebar.subheader("📈 Потребность на линиях:")
LINE_DEMANDS = {}
for line_num in range(1, 6):
    # Берем красивое название из словаря выше
    display_name = LINE_NAMES[line_num]
    LINE_DEMANDS[line_num] = st.sidebar.number_input(
        f"{display_name} (чел.):", 
        min_value=0, 
        max_value=18, 
        value=3 if line_num <= 4 else 2
    )

start_calculation = st.sidebar.button("⚡ Рассчитать график", type="primary")

# 5. ЛОГИКА РАСЧЕТА АЛГОРИТМА (Генерация вариантов + умные рокировки)
def run_distribution():
    available_ids = [uid for uid in employees.keys() if uid not in ABSENT_EMPLOYEES]
    
    def get_constraint_count(uid):
        if uid not in employees:
            return 0
        count = 0
        dont_want = employees[uid].get("does_not_want_with", None)
        if dont_want:
            if isinstance(dont_want, list):
                count += len(dont_want)
            else:
                count += 1
        return count

    # Функция одной случайной попытки расстановки
    def single_attempt():
        final_dist = {line: [] for line in range(1, 6)}
        assigned_ops = set()
        
        # Слегка перемешиваем порядок заполнения линий для разнообразия вариантов
        lines_order = sorted(
            LINE_PRIORITIES.keys(), 
            key=lambda x: LINE_PRIORITIES[x] + random.uniform(-4, 4), 
            reverse=True
        )

        for line_num in lines_order:
            required_count = LINE_DEMANDS.get(line_num, 0)
            
            while len(final_dist[line_num]) < required_count:
                candidates = [uid for uid in available_ids if uid not in assigned_ops]
                if not candidates:
                    break 

                filtered_candidates = []
                for uid in candidates:
                    if uid not in employees:
                        continue
                    has_conflict = False
                    for assigned_uid in final_dist[line_num]:
                        if check_relation(employees[uid].get("does_not_want_with", None), assigned_uid):
                            has_conflict = True
                            break
                        if check_relation(employees.get(assigned_uid, {}).get("does_not_want_with", None), uid):
                            has_conflict = True
                            break
                        if (uid, assigned_uid) in site_conflicts or (assigned_uid, uid) in site_conflicts:
                            has_conflict = True
                            break
                    if not has_conflict:
                        filtered_candidates.append(uid)

                if not filtered_candidates:
                    break 

                # Оценка кандидата со случайным разбросом, чтобы варианты не повторялись
                def get_best_score(uid):
                    score = LINE_PRIORITIES[line_num]
                    score += get_constraint_count(uid) * 8 
                    score += random.uniform(0, 18)  # Элемент случайности для новых комбинаций
                    for assigned_uid in final_dist[line_num]:
                        if check_relation(employees[uid].get("wants_with", None), assigned_uid):
                            score += 25
                            break
                    return score

                filtered_candidates.sort(key=get_best_score, reverse=True)
                best_candidate = filtered_candidates[0]
                
                if best_candidate is None or best_candidate not in employees:
                    break

                # Поиск желанного напарника (случайный выбор, если указан список)
                wants = employees[best_candidate].get("wants_with", None)
                partner_id = None
                if wants:
                    wants_list = list(wants) if isinstance(wants, list) else [wants]
                    random.shuffle(wants_list)
                    for p_id in wants_list:
                        if p_id in employees and p_id in available_ids and p_id not in assigned_ops:
                            partner_id = p_id
                            break

                can_take_partner = False
                if partner_id and partner_id in employees and len(final_dist[line_num]) + 1 < required_count:
                    partner_conflict = False
                    for assigned_uid in final_dist[line_num]:
                        if check_relation(employees[partner_id].get("does_not_want_with", None), assigned_uid) or check_relation(employees.get(assigned_uid, {}).get("does_not_want_with", None), partner_id):
                            partner_conflict = True
                            break
                        if (partner_id, assigned_uid) in site_conflicts or (assigned_uid, partner_id) in site_conflicts:
                            partner_conflict = True
                            break
                    if check_relation(employees[partner_id].get("does_not_want_with", None), best_candidate) or check_relation(employees[best_candidate].get("does_not_want_with", None), partner_id):
                        partner_conflict = True
                    if (partner_id, best_candidate) in site_conflicts or (best_candidate, partner_id) in site_conflicts:
                        partner_conflict = True
                        
                    if not partner_conflict:
                        can_take_partner = True

                if can_take_partner:
                    final_dist[line_num].append(best_candidate)
                    final_dist[line_num].append(partner_id)
                    assigned_ops.add(best_candidate)
                    assigned_ops.add(partner_id)
                else:
                    final_dist[line_num].append(best_candidate)
                    assigned_ops.add(best_candidate)
                    
        return final_dist, assigned_ops

    # Делаем 150 быстрых попыток за доли секунды и оставляем только те, где закрыто МАКСИМУМ мест
    best_attempts = []
    max_filled_slots = -1

    for _ in range(150):
        dist, ops = single_attempt()
        filled_count = len(ops)
        
        if filled_count > max_filled_slots:
            max_filled_slots = filled_count
            best_attempts = [(dist, ops)]
        elif filled_count == max_filled_slots:
            best_attempts.append((dist, ops))

    # Выбираем случайный вариант из числа самых полных расстановок
    chosen_dist, chosen_ops = random.choice(best_attempts)
    
    # Сортируем людей внутри каждой линии по ID для аккуратного отображения
    for line_num in chosen_dist:
        chosen_dist[line_num].sort()
        
    return chosen_dist, available_ids, chosen_ops

  # ==============================================================================
# 6. ОТОБРАЖЕНИЕ РЕЗУЛЬТАТОВ НА САЙТЕ
# ==============================================================================
if start_calculation:
    final_dist, av_ids, assigned_ops = run_distribution()
    st.success("🎉 Распределение успешно завершено!")
    
    cols = st.columns(5)
    for idx, line_num in enumerate(range(1, 6)):
        with cols[idx]:
            req = LINE_DEMANDS.get(line_num, 0)
            actual_count = len(final_dist[line_num])
            
            # Используем новое название линии для заголовка карточки
            display_name = LINE_NAMES.get(line_num, f"Линия {line_num}")
            st.subheader(f"📍 {display_name}")
            st.caption(f"План: {actual_count} из {req}")
            
            if final_dist[line_num]:
                for uid in final_dist[line_num]:
                    name = employees[uid]["name"]
                    role = employees[uid]["role"]
                    if role == "старший":
                        st.info(f"👑 **{name}**")
                    else:
                        st.write(f"🏃 {name}")
            else:
                st.error("❌ Простой линии")
                
            if actual_count < req:
                st.warning(f"⚠️ Нехватка: {req - actual_count} чел.")
                
    st.markdown("---")
    
    leftovers = []
    for uid in av_ids:
        if uid not in assigned_ops:
            name = employees[uid]["name"]
            if employees[uid]["role"] == "старший":
                leftovers.append(f"{name} 👑")
            else:
                leftovers.append(name)
                
    st.subheader("📦 Свободный остаток смены (Резерв)")
    if leftovers:
        st.write(", ".join(leftovers))
    else:
        st.write("*Все сотрудники распределены по рабочим местам.*")
else:
    st.info("💡 Нажмите кнопку **«Рассчитать график»** в левой панели, чтобы увидеть результат.")

