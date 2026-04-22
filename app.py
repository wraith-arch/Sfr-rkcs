import os
import glob
import pandas as pd
import streamlit as st
import io
import re
import numpy as np
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import tempfile

# ------------------------------------------------------------
# СЛОВАРЬ СООТВЕТСТВИЯ БУКВ СТОЛБЦАМ
# ------------------------------------------------------------
col = {
    'D': 3, 'E': 4, 'F': 5, 'G': 6, 'H': 7, 'I': 8, 'J': 9, 'K': 10, 'L': 11,
    'M': 12, 'N': 13, 'O': 14, 'P': 15,
    'Q': 16, 'R': 17, 'S': 18, 'T': 19, 'U': 20, 'V': 21, 'W': 22, 'X': 23,
    'Y': 24, 'Z': 25,
    'AA': 26, 'AB': 27, 'AC': 28,
    'AD': 29, 'AE': 30, 'AF': 31, 'AG': 32, 'AH': 33, 'AI': 34,
    'AJ': 35, 'AK': 36, 'AL': 37, 'AM': 38,
    'AN': 39, 'AO': 40, 'AP': 41,
    'AQ': 42, 'AR': 43, 'AS': 44, 'AT': 45,
    'AU': 46, 'AV': 47,
    'AW': 48, 'AX': 49,
    'AY': 50,
    'AZ': 51, 'BA': 52, 'BB': 53,
    'BC': 54,
    'BD': 55,
    'BE': 56,
    'BF': 57, 'BG': 58,
    'BH': 59, 'BI': 60, 'BJ': 61, 'BK': 62, 'BL': 63, 'BM': 64, 'BN': 65, 'BO': 66,
    'BP': 67,
    'BQ': 68,
    'BR': 69
}

# ------------------------------------------------------------
# СЛОВАРЬ ДЕТАЛЬНЫХ ПОДТЕМ (67 ШТУК)
# ------------------------------------------------------------
subtopics = {
    "1.1.1": {"col": col['D'], "name": "Общие вопросы ЕФС-1 (сроки, права, обязанности, статус и подтверждение приема отчетности)"},
    "1.1.2": {"col": col['E'], "name": "Заполнение ЕФС-1. Раздел 1. Подраздел 1.1 (Наемные работники / трудовые отношения)"},
    "1.1.3": {"col": col['F'], "name": "Заполнение ЕФС-1. Раздел 1. Подраздел 1.1 (Договоры ГПХ)"},
    "1.1.4": {"col": col['G'], "name": "Заполнение ЕФС-1. Раздел 1. Подраздел 1.2 (Страховой стаж)"},
    "1.1.5": {"col": col['H'], "name": "Заполнение ЕФС-1. Раздел 1. Подраздел 1.3 (Бюджетники, зарплата)"},
    "1.1.6": {"col": col['I'], "name": "Заполнение ЕФС-1. Раздел 2 (Сведения о начисленных страховых взносах)"},
    "1.1.7": {"col": col['J'], "name": "Сдача корректирующих форм за прошлые периоды (корректировка лицевого счета)"},
    "1.1.8": {"col": col['K'], "name": "Представление Формы 4-ФСС за периоды до 01.01.2023"},
    "1.1.9": {"col": col['L'], "name": "Протокол приема отчетности страхователя (код ошибки, причины непринятия отчета)"},
    "1.2.1": {"col": col['M'], "name": "Регистрация и снятие с учета ЮЛ, обособленных подразделений ЮЛ"},
    "1.2.2": {"col": col['N'], "name": "Регистрация и снятие с учета ИП и лиц, приравненных к ним"},
    "1.2.3": {"col": col['O'], "name": "Добровольное вступление в правоотношения по ОСС на случай временной нетрудоспособности и в связи с материнством"},
    "1.2.4": {"col": col['P'], "name": "Добровольное вступление в правоотношения по ОПС (в том числе самозанятые)"},
    "1.3.1": {"col": col['Q'], "name": "Подтверждение ОВЭД"},
    "1.3.2": {"col": col['R'], "name": "Скидки / надбавки"},
    "1.3.3": {"col": col['S'], "name": "Порядок исчисления страховых взносов по НС и ПЗ"},
    "1.3.4": {"col": col['T'], "name": "Зачет / возврат излишне уплаченных (взысканных) взносов, пеней, штрафов"},
    "1.3.5": {"col": col['U'], "name": "Акт совместной сверки (сверка со страхователем, Справка о состоянии расчетов)"},
    "1.3.6": {"col": col['V'], "name": "Камеральные / Выездные проверки"},
    "1.3.7": {"col": col['W'], "name": "Меры взыскания задолженности (взносы, пени)"},
    "1.3.8": {"col": col['X'], "name": "Уплата страховых взносов (сроки, реквизиты уплаты, ошибочное перечисление)"},
    "1.4.1": {"col": col['Y'], "name": "Финансовые санкции по 27-ФЗ, административные правонарушения по ч.1 ст.15.33.2 КоАП"},
    "1.4.2": {"col": col['Z'], "name": "Штрафы по 125-ФЗ, административные правонарушения по ч.2 ст.15.10,15.32, ч.1,ч.2,ч.3 ст.15.33 КоАП"},
    "1.5.1": {"col": col['AA'], "name": "Открытие ИЛС на работника (СНИЛС)"},
    "1.5.2": {"col": col['AB'], "name": "Изменение анкетных данных"},
    "1.5.3": {"col": col['AC'], "name": "Получение уведомления о регистрации в системе ИПУ"},
    "2.1.1": {"col": col['AD'], "name": "Пособие по временной нетрудоспособности (общие вопросы)"},
    "2.1.2": {"col": col['AE'], "name": "Пособие по беременности и родам (общие вопросы)"},
    "2.1.3": {"col": col['AF'], "name": "Единовременное пособие при рождении ребенка"},
    "2.1.4": {"col": col['AG'], "name": "Ежемесячное пособие по уходу за ребенком до 1,5 лет (общие вопросы)"},
    "2.1.5": {"col": col['AH'], "name": "Назначение пособий для граждан новых территорий (общие вопросы)"},
    "2.1.6": {"col": col['AI'], "name": "Проверка статусов выплаты пособий в информационных системах СФР"},
    "2.2.1": {"col": col['AJ'], "name": "Проактив. Порядок назначения и выплаты пособий работающим гражданам"},
    "2.2.2": {"col": col['AK'], "name": "Проактив. Технические вопросы проактивного назначения пособий"},
    "2.2.3": {"col": col['AL'], "name": "ЭЛН. Листок нетрудоспособности"},
    "2.2.4": {"col": col['AM'], "name": "ЭЛН. Технические вопросы (статус, спецификация сервиса, ошибки обработки)"},
    "2.3.1": {"col": col['AN'], "name": "Возмещение дополнительных выходных дней по уходу за ребенком-инвалидом (общие вопросы)"},
    "2.3.2": {"col": col['AO'], "name": "Возмещение расходов на погребение страхователям и службе похоронного дела"},
    "2.3.3": {"col": col['AP'], "name": "Технические вопросы по возмещению расходов страхователям"},
    "2.4.1": {"col": col['AQ'], "name": "Субсидии при трудоустройстве безработных (362 ПП до 01.01.2024)"},
    "2.4.2": {"col": col['AR'], "name": "Субсидии при трудоустройстве безработных (трудоустройство инвалидов, приказ №2712)"},
    "2.4.3": {"col": col['AS'], "name": "Субсидии при трудоустройстве безработных (поддержка работников из другой местности или других территорий, приказ № 2713)"},
    "2.4.4": {"col": col['AT'], "name": "Субсидии при трудоустройстве безработных (стимулирование найма, приказ №2714)"},
    "2.5.1": {"col": col['AU'], "name": "Камеральные / Выездные проверки (по ВНиМ)"},
    "2.5.2": {"col": col['AV'], "name": "Финансовые санкции (штрафы), административные правонарушения по 255-ФЗ"},
    "2.6.1": {"col": col['AW'], "name": "Добровольщики. Общие вопросы по назначению и выплате, способы обращения"},
    "2.6.2": {"col": col['AX'], "name": "Добровольщики. Технические вопросы"},
    "2.7.1": {"col": col['AY'], "name": "Специальная социальная выплата медработникам (Постановление №2568)"},
    "3.1.1": {"col": col['AZ'], "name": "Расследование несчастных случаев"},
    "3.1.2": {"col": col['BA'], "name": "Расследование профессиональных заболеваний"},
    "3.1.3": {"col": col['BB'], "name": "Порядок оплаты листков нетрудоспособности в связи с НС и профзаболеваний"},
    "3.2.1": {"col": col['BC'], "name": "Отпуск (сверх ежегодно оплачиваемого)"},
    "3.3.1": {"col": col['BD'], "name": "Постановление Правительства РФ № 824"},
    "3.4.1": {"col": col['BE'], "name": "Финансовое обеспечение предупредительных мер"},
    "3.5.1": {"col": col['BF'], "name": "Камеральные и выездные проверки (расходы по НСиПЗ)"},
    "3.5.2": {"col": col['BG'], "name": "Возмещение излишне понесенных расходов и/или взыскание штрафных санкций"},
    "4.1.1": {"col": col['BH'], "name": "Доверенность (МЧД)"},
    "4.1.2": {"col": col['BI'], "name": "ЭДО (подключение по вопросам пенсионного страхования)"},
    "4.1.3": {"col": col['BJ'], "name": "СЭДО (подключение по вопросам социального страхования)"},
    "4.1.4": {"col": col['BK'], "name": "Реестры ПВСО (сведения для назначения и выплаты пособий по ВНиМ)"},
    "4.1.5": {"col": col['BL'], "name": "Взаимодействие с историческими системами ПК БПИ и др."},
    "4.1.6": {"col": col['BM'], "name": "Сервис Кабинет страхователя по ОПС (методология и технические вопросы)"},
    "4.1.7": {"col": col['BN'], "name": "Сервис Кабинет страхователя по ОСС (вопросы методологии)"},
    "4.1.8": {"col": col['BO'], "name": "Сервис Кабинет страхователя по ОСС (технические вопросы)"},
    "4.2.1": {"col": col['BP'], "name": "Техническая поддержка (обращения страхователей в АСТП СФР)"},
    "4.3.1": {"col": col['BQ'], "name": "Заблаговременная работа (оценка пенсионных прав, документы, уточняющие справки, льготный стаж)"},
    "5.1.1": {"col": col['BR'], "name": "Возможные обращения, не относящиеся к взаимодействию со страхователями, в т.ч. от ФЛ"},
}

# ------------------------------------------------------------
# ГРУППЫ ТЕМ
# ------------------------------------------------------------
groups = {
    "1.1 - Прием отчетности": [col['D'], col['E'], col['F'], col['G'], col['H'], col['I'], col['J'], col['K'], col['L']],
    "1.2 - Регистрация страхователей": [col['M'], col['N'], col['O'], col['P']],
    "1.3 - Страховые взносы": [col['Q'], col['R'], col['S'], col['T'], col['U'], col['V'], col['W'], col['X']],
    "1.4 - Финансовые санкции/штрафы": [col['Y'], col['Z']],
    "1.5 - Регистрация в системе ИПУ": [col['AA'], col['AB'], col['AC']],
    "2.1 - Особенности назначения и выплаты пособий работающим гражданам (Общие вопросы)": [col['AD'], col['AE'], col['AF'], col['AG'], col['AH'], col['AI']],
    "2.2 - ЭЛН и Проактив": [col['AJ'], col['AK'], col['AL'], col['AM']],
    "2.3 - Возмещение расходов": [col['AN'], col['AO'], col['AP']],
    "2.4 - Субсидии при трудоустройстве безработных": [col['AQ'], col['AR'], col['AS'], col['AT']],
    "2.5 - Проведение проверок": [col['AU'], col['AV']],
    "2.6 - Добровольно застрахованные": [col['AW'], col['AX']],
    "2.7 - Выплаты медицинским работникам": [col['AY']],
    "3.1 - Расследование несчастных случаев...": [col['AZ'], col['BA'], col['BB']],
    "3.2 - Отпуск": [col['BC']],
    "3.3 - Постановление Правительства РФ № 824": [col['BD']],
    "3.4 - Финансовое обеспечение предупредительных мер": [col['BE']],
    "3.5 - Проведение проверок (расходы по НСиПЗ)": [col['BF'], col['BG']],
    "4.1 - Электронный документооборот": [col['BH'], col['BI'], col['BJ'], col['BK'], col['BL'], col['BM'], col['BN'], col['BO']],
    "4.2 - Техническая поддержка СФР": [col['BP']],
    "4.3 - Заблаговременная работа": [col['BQ']],
    "5.1 - ИНОЕ": [col['BR']]
}

# ------------------------------------------------------------
# РАЗДЕЛЫ
# ------------------------------------------------------------
sections = {
    "Раздел I - Персонифицированный учет и администрирование страховых взносов": [
        "1.1 - Прием отчетности", "1.2 - Регистрация страхователей", "1.3 - Страховые взносы",
        "1.4 - Финансовые санкции/штрафы", "1.5 - Регистрация в системе ИПУ"
    ],
    "Раздел II - Временная нетрудоспособность и материнство": [
        "2.1 - Особенности назначения и выплаты пособий работающим гражданам (Общие вопросы)",
        "2.2 - ЭЛН и Проактив", "2.3 - Возмещение расходов",
        "2.4 - Субсидии при трудоустройстве безработных", "2.5 - Проведение проверок",
        "2.6 - Добровольно застрахованные", "2.7 - Выплаты медицинским работникам"
    ],
    "Раздел III - Профессиональные риски": [
        "3.1 - Расследование несчастных случаев...", "3.2 - Отпуск",
        "3.3 - Постановление Правительства РФ № 824", "3.4 - Финансовое обеспечение предупредительных мер",
        "3.5 - Проведение проверок (расходы по НСиПЗ)"
    ],
    "Раздел IV - Прочие консультации по общим вопросам взаимодействия со страхователями": [
        "4.1 - Электронный документооборот", "4.2 - Техническая поддержка СФР", "4.3 - Заблаговременная работа"
    ],
    "Раздел V - Иные консультации": ["5.1 - ИНОЕ"]
}

# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ (без изменений)
# ------------------------------------------------------------
def find_data_start(df):
    for i, row in df.iterrows():
        if str(row[0]).strip() == '1':
            return i
    return None

def find_total_row(df, start_idx):
    for i in range(start_idx, len(df)):
        if str(df.iloc[i, 1]).strip() == 'Всего':
            return i
    return None

def extract_date(filename):
    match = re.search(r'(\d{2}\.\d{2}\.\d{4})', filename)
    if match:
        return match.group(1)
    return None

def process_file(file_path):
    df = pd.read_excel(file_path, header=None, dtype=str)
    start = find_data_start(df)
    if start is None:
        return None, None
    total_row_idx = find_total_row(df, start)
    if total_row_idx is None:
        return None, None

    region_data = df.iloc[start:total_row_idx].copy()
    region_data = region_data[region_data[1].notna() & (region_data[1].str.strip() != '')]

    numeric_cols = list(range(3, 70))
    for c in numeric_cols:
        region_data[c] = pd.to_numeric(region_data[c], errors='coerce').fillna(0)

    day_data = {}
    for _, row in region_data.iterrows():
        region_name = row[1].strip()
        specialists = pd.to_numeric(row[2], errors='coerce') if pd.notna(row[2]) else 0
        total_calls = row[numeric_cols].sum()
        topic_sums = {group: row[col_indices].sum() for group, col_indices in groups.items()}
        subtopic_sums = {code: row[info['col']] for code, info in subtopics.items()}
        day_data[region_name] = {
            'specialists': specialists,
            'total_calls': total_calls,
            'topic_sums': topic_sums,
            'subtopic_sums': subtopic_sums
        }

    daily_total_calls = sum(d['total_calls'] for d in day_data.values())
    daily_total_specialists = pd.to_numeric(df.iloc[total_row_idx, 2], errors='coerce')
    if pd.isna(daily_total_specialists):
        daily_total_specialists = sum(d['specialists'] for d in day_data.values())

    return day_data, daily_total_calls, daily_total_specialists

def load_all_data(file_paths, progress_callback=None):
    """
    Загружает данные из списка путей к файлам.
    """
    region_master = {}
    region_daily = {}
    total_calls_all = 0
    total_specialists_all = 0
    num_files = 0

    for i, file_path in enumerate(file_paths):
        date = extract_date(os.path.basename(file_path))
        if not date:
            continue
        day_data, day_calls, day_specialists = process_file(file_path)
        if day_data is None:
            continue
        num_files += 1
        total_calls_all += day_calls
        total_specialists_all += day_specialists

        for region, data in day_data.items():
            if region not in region_master:
                region_master[region] = {
                    'specialists_sum': 0,
                    'total_calls': 0,
                    'topic_sums': {g: 0 for g in groups},
                    'subtopic_sums': {code: 0 for code in subtopics}
                }
            region_master[region]['specialists_sum'] += data['specialists']
            region_master[region]['total_calls'] += data['total_calls']
            for g, v in data['topic_sums'].items():
                region_master[region]['topic_sums'][g] += v
            for code, v in data['subtopic_sums'].items():
                region_master[region]['subtopic_sums'][code] += v

            if region not in region_daily:
                region_daily[region] = []
            region_daily[region].append({
                'date': date,
                'calls': data['total_calls'],
                'specialists': data['specialists']
            })

        if progress_callback:
            progress_callback((i+1)/len(file_paths))

    avg_specialists = total_specialists_all / num_files if num_files > 0 else 0
    return region_master, region_daily, total_calls_all, avg_specialists, num_files, total_specialists_all

def compute_total_stats(region_master, num_files):
    total_calls = sum(r['total_calls'] for r in region_master.values())
    total_specialists = sum(r['specialists_sum'] for r in region_master.values())
    avg_specialists = total_specialists / num_files if num_files > 0 else 0
    topic_totals = {g: 0 for g in groups}
    for r in region_master.values():
        for g, v in r['topic_sums'].items():
            topic_totals[g] += v
    return total_calls, total_specialists, avg_specialists, topic_totals

def detect_anomalies(calls_list, method='zscore', threshold=2):
    if len(calls_list) < 3:
        return []
    arr = np.array(calls_list)
    if method == 'zscore':
        mean = np.mean(arr)
        std = np.std(arr)
        if std == 0:
            return []
        zscores = np.abs((arr - mean) / std)
        outliers = np.where(zscores > threshold)[0]
    elif method == 'iqr':
        q1 = np.percentile(arr, 25)
        q3 = np.percentile(arr, 75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = np.where((arr < lower) | (arr > upper))[0]
    else:
        raise ValueError("Unsupported method")
    return outliers.tolist()

# ------------------------------------------------------------
# ФУНКЦИИ ЭКСПОРТА (Excel и HTML) - без изменений
# ------------------------------------------------------------
def export_excel_general(region_master, total_calls_all, avg_specialists, num_files, total_specialists_all):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        pd.DataFrame({
            'Показатель': ['Обработано файлов', 'Всего обращений', 'Среднее специалистов в день', 'Суммарно специалистов за все дни'],
            'Значение': [num_files, total_calls_all, avg_specialists, total_specialists_all]
        }).to_excel(writer, sheet_name='Общая статистика', index=False)

        region_summary = []
        for reg, data in region_master.items():
            avg_spec_region = data['specialists_sum'] / num_files if num_files > 0 else 0
            load_region = data['total_calls'] / data['specialists_sum'] if data['specialists_sum'] > 0 else 0
            region_summary.append({
                'Регион': reg,
                'Обращений': data['total_calls'],
                'Специалистов (среднее)': f"{avg_spec_region:.1f}",
                'Нагрузка (обращений на специалиста в день)': f"{load_region:.1f}"
            })
        df_regions = pd.DataFrame(region_summary).sort_values('Обращений', ascending=False)
        df_regions.to_excel(writer, sheet_name='Регионы', index=False)

        _, _, _, topic_totals = compute_total_stats(region_master, num_files)
        topics_list = [(g, c) for g, c in topic_totals.items() if c > 0]
        topics_list.sort(key=lambda x: x[1], reverse=True)
        df_topics = pd.DataFrame(topics_list, columns=['Тема', 'Количество'])
        df_topics['Доля (%)'] = df_topics['Количество'] / total_calls_all * 100
        df_topics.to_excel(writer, sheet_name='Все темы', index=False)

    output.seek(0)
    return output

def export_excel_region(region_name, region_data, num_files):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        total_calls = region_data['total_calls']
        specialists_sum = region_data['specialists_sum']
        avg_specialists = specialists_sum / num_files if num_files > 0 else 0
        load_per_specialist = total_calls / specialists_sum if specialists_sum > 0 else 0

        pd.DataFrame({
            'Показатель': ['Регион', 'Обработано дней', 'Всего обращений', 'Среднее специалистов в день', 'Нагрузка (обращений на специалиста в день)'],
            'Значение': [region_name, num_files, total_calls, f"{avg_specialists:.1f}", f"{load_per_specialist:.1f}"]
        }).to_excel(writer, sheet_name='Статистика региона', index=False)

        topic_list = [(g, c) for g, c in region_data['topic_sums'].items() if c > 0]
        topic_list.sort(key=lambda x: x[1], reverse=True)
        df_topics = pd.DataFrame(topic_list, columns=['Тема', 'Количество'])
        df_topics['Доля (%)'] = df_topics['Количество'] / total_calls * 100
        df_topics.to_excel(writer, sheet_name='Темы региона', index=False)

        section_stats = []
        for section_name, topic_names in sections.items():
            section_total = sum(region_data['topic_sums'][t] for t in topic_names if t in region_data['topic_sums'])
            if section_total > 0:
                section_stats.append((section_name, section_total, section_total/total_calls*100))
        df_sections = pd.DataFrame(section_stats, columns=['Раздел', 'Количество', 'Доля (%)'])
        df_sections.to_excel(writer, sheet_name='Разделы региона', index=False)

    output.seek(0)
    return output

def export_html_general(region_master, total_calls_all, avg_specialists, num_files, total_specialists_all):
    total_calls, total_specialists, avg_specialists_total, topic_totals = compute_total_stats(region_master, num_files)
    load_per_specialist = total_calls / total_specialists if total_specialists > 0 else 0

    topic_list = [(g, c) for g, c in topic_totals.items() if c > 0]
    topic_list.sort(key=lambda x: x[1], reverse=True)
    top10 = topic_list[:10]
    html_top10 = "<table class='dataframe'><thead><tr><th>Тема</th><th>Количество</th><th>Доля (%)</th></tr></thead><tbody>"
    for t, c in top10:
        pct = c / total_calls * 100
        html_top10 += f"<tr><td>{t}</td><td>{c:,}</td><td>{pct:.1f}%</td></tr>"
    html_top10 += "</tbody></table>"

    section_stats = []
    for section_name, topic_names in sections.items():
        section_total = sum(topic_totals[t] for t in topic_names if t in topic_totals)
        if section_total > 0:
            section_stats.append((section_name, section_total, section_total/total_calls*100))
    html_sections = "<table class='dataframe'><thead><tr><th>Раздел</th><th>Количество</th><th>Доля (%)</th></tr></thead><tbody>"
    for s, c, p in section_stats:
        html_sections += f"<tr><td>{s}</td><td>{c:,}</td><td>{p:.1f}%</td></tr>"
    html_sections += "</tbody></table>"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Отчёт по обращениям СФР</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.4; }}
            h1, h2 {{ color: #2c3e50; }}
            .metric {{ font-size: 1.2em; margin: 10px 0; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .footer {{ margin-top: 30px; font-size: 0.8em; color: #7f8c8d; text-align: center; }}
        </style>
    </head>
    <body>
        <h1>Анализ обращений в контакт-центры СФР</h1>
        <div class="metric">
            <strong>Период:</strong> {num_files} дней<br>
            <strong>Всего обращений:</strong> {total_calls:,}<br>
            <strong>Среднее количество специалистов в день:</strong> {avg_specialists_total:.1f}<br>
            <strong>Нагрузка на специалиста (средняя в день):</strong> {load_per_specialist:.1f} обращений на специалиста в день
        </div>
        <h2>Топ-10 тем по количеству обращений</h2>
        {html_top10}
        <h2>Распределение по разделам</h2>
        {html_sections}
        <div class="footer">Отчёт сгенерирован автоматически. Для печати используйте Ctrl+P → Сохранить как PDF.</div>
    </body>
    </html>
    """
    return html_content

def export_html_region(region_name, region_data, num_files):
    total_calls = region_data['total_calls']
    specialists_sum = region_data['specialists_sum']
    avg_specialists = specialists_sum / num_files if num_files > 0 else 0
    load_per_specialist = total_calls / specialists_sum if specialists_sum > 0 else 0

    topic_list = [(g, c) for g, c in region_data['topic_sums'].items() if c > 0]
    topic_list.sort(key=lambda x: x[1], reverse=True)
    top10 = topic_list[:10]
    html_top10 = "<table class='dataframe'><thead><tr><th>Тема</th><th>Количество</th><th>Доля (%)</th></tr></thead><tbody>"
    for t, c in top10:
        pct = c / total_calls * 100
        html_top10 += f"<tr><td>{t}</td><td>{c:,}</td><td>{pct:.1f}%</td></tr>"
    html_top10 += "</tbody></table>"

    section_stats = []
    for section_name, topic_names in sections.items():
        section_total = sum(region_data['topic_sums'][t] for t in topic_names if t in region_data['topic_sums'])
        if section_total > 0:
            section_stats.append((section_name, section_total, section_total/total_calls*100))
    html_sections = "<table class='dataframe'><thead><tr><th>Раздел</th><th>Количество</th><th>Доля (%)</th></tr></thead><tbody>"
    for s, c, p in section_stats:
        html_sections += f"<tr><td>{s}</td><td>{c:,}</td><td>{p:.1f}%</td></tr>"
    html_sections += "</tbody></table>"

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Отчёт по региону {region_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.4; }}
            h1, h2 {{ color: #2c3e50; }}
            .metric {{ font-size: 1.2em; margin: 10px 0; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .footer {{ margin-top: 30px; font-size: 0.8em; color: #7f8c8d; text-align: center; }}
        </style>
    </head>
    <body>
        <h1>Анализ обращений в контакт-центры СФР</h1>
        <h2>Регион: {region_name}</h2>
        <div class="metric">
            <strong>Период:</strong> {num_files} дней<br>
            <strong>Всего обращений:</strong> {total_calls:,}<br>
            <strong>Среднее количество специалистов в день:</strong> {avg_specialists:.1f}<br>
            <strong>Нагрузка на специалиста (средняя в день):</strong> {load_per_specialist:.1f} обращений на специалиста в день
        </div>
        <h2>Топ-10 тем</h2>
        {html_top10}
        <h2>Распределение по разделам</h2>
        {html_sections}
        <div class="footer">Отчёт сгенерирован автоматически. Для печати используйте Ctrl+P → Сохранить как PDF.</div>
    </body>
    </html>
    """
    return html_content

def export_excel_regions_table(df_regions):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_regions.to_excel(writer, sheet_name='Регионы', index=False)
    output.seek(0)
    return output

def export_excel_anomalies(anomaly_data, anomaly_region, method, threshold):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        rows = []
        if anomaly_region == "Все регионы":
            for reg, details in anomaly_data.items():
                for date, val in zip(details['dates'], details['values']):
                    rows.append({
                        'Регион': reg,
                        'Дата': date,
                        'Количество обращений': val
                    })
        else:
            for date, val in zip(anomaly_data['dates'], anomaly_data['values']):
                rows.append({
                    'Регион': anomaly_region,
                    'Дата': date,
                    'Количество обращений': val
                })
        if rows:
            df = pd.DataFrame(rows)
            df = df.sort_values(['Регион', 'Дата'])
            info_df = pd.DataFrame({
                'Параметр': ['Регион анализа', 'Метод обнаружения', 'Порог (для Z-оценки)'],
                'Значение': [anomaly_region, method, threshold if method == 'zscore' else 'не применяется']
            })
            info_df.to_excel(writer, sheet_name='Параметры', index=False)
            df.to_excel(writer, sheet_name='Аномалии', index=False)
        else:
            pd.DataFrame({'Сообщение': ['Аномалий не обнаружено']}).to_excel(writer, sheet_name='Аномалии', index=False)
    output.seek(0)
    return output

# ------------------------------------------------------------
# ГРАФИКИ PLOTLY (без изменений)
# ------------------------------------------------------------
def plot_top_topics_plotly(topic_totals, total_calls, title="Топ-10 тем", top_n=10):
    topic_list = [(g, c) for g, c in topic_totals.items() if c > 0]
    topic_list.sort(key=lambda x: x[1], reverse=True)
    top = topic_list[:top_n]
    if not top:
        return None
    names = [t[0][:60] for t in top][::-1]
    values = [t[1] for t in top][::-1]
    pcts = [v/total_calls*100 for v in values]
    labels = [f"{n}: {v:,} ({p:.1f}%)" for n, v, p in zip(names, values, pcts)]
    
    fig = go.Figure(go.Bar(
        x=values, y=names, orientation='h',
        text=labels, textposition='outside',
        marker=dict(color=values, colorscale='Blues', showscale=False),
        hovertemplate='%{y}: %{x:,} обращений<extra></extra>'
    ))
    max_val = max(values) if values else 1
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor='center'),
        xaxis_title="Количество обращений",
        yaxis_title=None,
        yaxis=dict(showticklabels=False),
        xaxis=dict(range=[0, max_val * 2.0]),
        height=500,
        margin=dict(l=10, r=150, t=50, b=10)
    )
    return fig

def plot_sections_pie_plotly(section_stats, total_calls, title="Распределение по разделам"):
    if not section_stats:
        return None
    section_stats_sorted = sorted(section_stats, key=lambda x: x[1], reverse=True)
    labels = [s[0] for s in section_stats_sorted]
    values = [s[1] for s in section_stats_sorted]
    percentages = [v / total_calls * 100 for v in values]
    legend_labels = [f"{label} ({pct:.1f}%)" for label, pct in zip(labels, percentages)]
    
    fig = go.Figure(go.Pie(
        labels=legend_labels,
        values=values,
        textinfo='percent',
        textposition='outside',
        insidetextorientation='horizontal',
        hole=0.45,
        marker=dict(line=dict(color='white', width=2)),
        hovertemplate='%{label}<br>%{value:,} обращений (%{percent})<extra></extra>'
    ))
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor='center'),
        width=550,
        height=500,
        showlegend=True,
        legend=dict(
            title="Разделы",
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5
        ),
        margin=dict(l=20, r=20, t=80, b=80)
    )
    return fig

def plot_timeline_plotly(dates, calls, outliers_dates, outliers_values, title="Динамика обращений"):
    try:
        dates_dt = [datetime.strptime(d, '%d.%m.%Y') for d in dates]
    except:
        dates_dt = dates
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=dates_dt, y=calls, mode='lines+markers', name='Обращения', line=dict(color='blue')))
    if len(calls) >= 3:
        window = 3
        ma = np.convolve(calls, np.ones(window)/window, mode='valid')
        fig.add_trace(go.Scatter(x=dates_dt[window-1:], y=ma, mode='lines', name='Скользящее среднее (3 дня)', line=dict(dash='dash', color='gray')))
    if outliers_dates:
        outlier_indices = [dates.index(d) for d in outliers_dates if d in dates]
        outlier_vals = [calls[i] for i in outlier_indices]
        fig.add_trace(go.Scatter(x=[dates_dt[i] for i in outlier_indices], y=outlier_vals, mode='markers', name='Аномалии', marker=dict(color='red', size=12)))
    fig.update_layout(
        title=title,
        xaxis_title="Дата",
        yaxis_title="Количество обращений",
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
    )
    return fig

def plot_subtopics_plotly(subtopic_data, total_calls_region, total_section_calls, region_label, section_name):
    if not subtopic_data:
        return None
    
    subtopic_data_rev = subtopic_data[::-1]
    
    codes = [item[0] for item in subtopic_data_rev]
    values = [item[1] for item in subtopic_data_rev]
    
    y_labels = []
    hover_texts = []
    for code, cnt in subtopic_data_rev:
        short_name = subtopics[code]['name'][:55] + ('...' if len(subtopics[code]['name']) > 55 else '')
        y_labels.append(f"{code} - {short_name}")
        hover_texts.append(f"{subtopics[code]['name']}<br>Количество: {cnt:,}")
    
    custom_text = []
    for code, cnt in subtopic_data_rev:
        pct_region = cnt / total_calls_region * 100
        text = f"{cnt:,} ({pct_region:.1f}% от {region_label})"
        if total_section_calls is not None and total_section_calls > 0:
            pct_section = cnt / total_section_calls * 100
            text += f", {pct_section:.1f}% от раздела"
        custom_text.append(text)
    
    fig = go.Figure(go.Bar(
        x=values, y=y_labels, orientation='h',
        text=custom_text, textposition='outside',
        marker=dict(color=values, colorscale='Blues', showscale=False),
        hovertemplate='%{hovertext}<extra></extra>',
        hovertext=hover_texts
    ))
    
    max_val = max(values) if values else 1
    height = max(400, len(values) * 30 + 100)
    title = f"Детальные подтемы"
    if section_name != "Все подтемы":
        title += f" в разделе «{section_name}»"
    title += f" для {region_label}"
    
    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor='center'),
        xaxis_title="Количество обращений",
        yaxis_title=None,
        yaxis=dict(automargin=True, tickfont=dict(size=10)),
        xaxis=dict(range=[0, max_val * 1.5]),
        height=height,
        margin=dict(l=150, r=200, t=80, b=50),
        showlegend=False
    )
    return fig

# ------------------------------------------------------------
# ОСНОВНЫЕ ФУНКЦИИ ОТОБРАЖЕНИЯ (ТОЛЬКО PLOTLY)
# ------------------------------------------------------------
def show_general_stats_plotly(total_calls, total_specialists, avg_specialists, topic_totals, num_files):
    load_per_specialist = total_calls / total_specialists if total_specialists > 0 else 0

    phone_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.362 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.338 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
    users_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
    chart_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>'

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{phone_svg} Всего обращений</div>
            <div class="metric-value">{total_calls:,}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{users_svg} Специалистов (среднее за период)</div>
            <div class="metric-value">{avg_specialists:.1f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{chart_svg} Нагрузка на специалиста (средняя в день)</div>
            <div class="metric-value">{load_per_specialist:.1f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="margin-top: 3rem;"></div>', unsafe_allow_html=True)

    left_col, right_col = st.columns([7, 5], gap="large")
    
    with left_col:
        fig_top = plot_top_topics_plotly(topic_totals, total_calls, title=f"Топ-10 тем по всем регионам", top_n=10)
        if fig_top:
            st.plotly_chart(fig_top, use_container_width=True)
    
    with right_col:
        section_stats = []
        for section_name, topic_names in sections.items():
            section_total = sum(topic_totals[t] for t in topic_names if t in topic_totals)
            if section_total > 0:
                section_stats.append((section_name, section_total, section_total/total_calls*100))
        fig_sect = plot_sections_pie_plotly(section_stats, total_calls, title="Распределение по разделам")
        if fig_sect:
            st.plotly_chart(fig_sect, use_container_width=True)

def show_region_stats_plotly(region_data, region_name, num_files):
    total_calls = region_data['total_calls']
    specialists_sum = region_data['specialists_sum']
    avg_specialists = specialists_sum / num_files if num_files > 0 else 0
    load_per_specialist = total_calls / specialists_sum if specialists_sum > 0 else 0

    phone_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.362 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.338 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
    users_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
    chart_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>'

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{phone_svg} Обращений в регионе</div>
            <div class="metric-value">{total_calls:,}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{users_svg} Специалистов (среднее за период)</div>
            <div class="metric-value">{avg_specialists:.1f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{chart_svg} Нагрузка на специалиста (средняя в день)</div>
            <div class="metric-value">{load_per_specialist:.1f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="margin-top: 3rem;"></div>', unsafe_allow_html=True)

    left_col, right_col = st.columns([7, 5], gap="large")
    
    with left_col:
        fig_top = plot_top_topics_plotly(region_data['topic_sums'], total_calls, title=f"Топ-10 тем в регионе {region_name}", top_n=10)
        if fig_top:
            st.plotly_chart(fig_top, use_container_width=True)
    
    with right_col:
        section_stats = []
        for section_name, topic_names in sections.items():
            section_total = sum(region_data['topic_sums'][t] for t in topic_names if t in region_data['topic_sums'])
            if section_total > 0:
                section_stats.append((section_name, section_total, section_total/total_calls*100))
        fig_sect = plot_sections_pie_plotly(section_stats, total_calls, title=f"Распределение по разделам в регионе {region_name}")
        if fig_sect:
            st.plotly_chart(fig_sect, use_container_width=True)

# ------------------------------------------------------------
# ОСНОВНОЙ БЛОК STREAMLIT
# ------------------------------------------------------------
def main():
    st.set_page_config(page_title="Анализ обращений СФР", layout="wide")
    
    # CSS (тот же, что был)
    st.markdown("""
    <style>
        .stApp { background-color: #f5f7fb; }
        .metric-card {
            background: white;
            border-radius: 20px;
            padding: 1rem 0.5rem;
            box-shadow: 0 8px 20px rgba(0,0,0,0.05);
            text-align: center;
            transition: 0.2s;
        }
        .metric-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 24px rgba(0,0,0,0.1);
        }
        .metric-label {
            font-size: 1.1rem;
            color: #4b5563;
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }
        .metric-value {
            font-size: 1.8rem;
            font-weight: 700;
            color: #1e293b;
        }
        .custom-title {
            font-size: 1.4rem;
            text-align: center;
            font-weight: 300;
            margin-top: -1rem;
            margin-bottom: 1rem;
        }
        .button-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            margin-top: 0.5rem;
        }
        .success-check {
            background: white;
            border-radius: 40px;
            padding: 0.3rem 1rem;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            text-align: center;
            color: #059669;
            font-weight: 600;
            font-size: 0.9rem;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-top: 0.5rem;
            width: auto;
            min-width: 200px;
        }
        .stTextInput label, .stSelectbox label {
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            color: #1e293b !important;
        }
        .custom-label {
            font-size: 1.1rem;
            font-weight: 600;
            color: #1e293b;
            margin-bottom: 0.3rem;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .header-with-icon {
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 1.5rem;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        .anomaly-chip {
            background: #fee2e2;
            border-radius: 40px;
            padding: 0.3rem 1rem;
            text-align: center;
            display: inline-block;
            margin: 0.2rem;
            font-weight: 500;
            color: #b91c1c;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Шапка
    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        # Проверяем наличие логотипа в репозитории или используем эмодзи
        if os.path.exists("logo_sfr.png"):
            st.image("logo_sfr.png", width=80)
        elif os.path.exists("logo_sfr.jpg"):
            st.image("logo_sfr.jpg", width=80)
        else:
            st.markdown("### 🏛️ СФР")
    with col2:
        st.markdown("<h1 class='custom-title'>Анализ обращений в контакт-центры СФР</h1>", unsafe_allow_html=True)
    with col3:
        st.markdown(
            "<div style='text-align: right; margin-top: 20px;'>"
            "<small>Creator: <b>Земсков Алексей Анатольевич</b></small>"
            "</div>",
            unsafe_allow_html=True
        )
    
    with st.sidebar:
        st.header("Настройки визуализации")
        st.info("Все графики интерактивные (Plotly)")
        top_n = st.slider("Количество тем в топе:", min_value=5, max_value=20, value=10, step=1)
        st.markdown("---")
    
    # ------------------------------------------------------------
    # ЗАГРУЗКА ФАЙЛОВ ЧЕРЕЗ st.file_uploader
    # ------------------------------------------------------------
    folder_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7l-2-2H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2Z"/></svg>'
    st.markdown(f'<div class="custom-label">{folder_svg} Загрузите Excel-отчёты (несколько файлов):</div>', unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "",
        type=["xlsx"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )
    
    st.markdown('<div class="button-container">', unsafe_allow_html=True)
    load_clicked = st.button("Загрузить и проанализировать", key="load_btn")
    
    if load_clicked:
        if not uploaded_files:
            st.error("Пожалуйста, загрузите хотя бы один Excel-файл.")
        else:
            # Сохраняем загруженные файлы во временную директорию
            with tempfile.TemporaryDirectory() as tmpdir:
                file_paths = []
                for uploaded_file in uploaded_files:
                    tmp_path = os.path.join(tmpdir, uploaded_file.name)
                    with open(tmp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    file_paths.append(tmp_path)
                
                with st.spinner("Загрузка данных..."):
                    progress_bar = st.progress(0)
                    def update_progress(progress):
                        progress_bar.progress(progress)
                    region_master, region_daily, total_calls_all, avg_specialists, num_files, total_specialists_all = load_all_data(file_paths, progress_callback=update_progress)
                    progress_bar.empty()
                
                if region_master is None or total_calls_all == 0:
                    st.error("Ошибка: не удалось обработать файлы. Проверьте формат (должны быть отчёты, совместимые с исходной структурой).")
                    st.session_state['load_success'] = False
                else:
                    st.session_state['region_master'] = region_master
                    st.session_state['region_daily'] = region_daily
                    st.session_state['total_calls_all'] = total_calls_all
                    st.session_state['avg_specialists'] = avg_specialists
                    st.session_state['num_files'] = num_files
                    st.session_state['total_specialists_all'] = total_specialists_all
                    st.session_state['data_loaded'] = True
                    st.session_state['load_success'] = True
                    # Очищаем старые временные файлы автоматически (блок with tempfile уже удалил)
    
    if st.session_state.get('load_success', False):
        check_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>'
        st.markdown(f'<div class="success-check">{check_svg} Данные успешно загружены</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.session_state.get('data_loaded', False):
        region_master = st.session_state['region_master']
        region_daily = st.session_state['region_daily']
        total_calls_all = st.session_state['total_calls_all']
        avg_specialists = st.session_state['avg_specialists']
        num_files = st.session_state['num_files']
        total_specialists_all = st.session_state['total_specialists_all']
        
        chart_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>'
        alert_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
        paperclip_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>'
        search_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
        
        st.markdown(f'<div class="custom-label">{search_svg} Выберите регион для анализа:</div>', unsafe_allow_html=True)
        regions_list = ["Все регионы"] + sorted(region_master.keys())
        selected_option = st.selectbox("", regions_list, key="main_region_select", label_visibility="collapsed")
        
        tab_names = ["Основная статистика", "Регионы и темы", "Аномалии", "Экспорт"]
        if "active_tab" not in st.session_state:
            st.session_state.active_tab = tab_names[0]
        
        cols = st.columns(len(tab_names))
        for i, name in enumerate(tab_names):
            with cols[i]:
                if st.button(name, key=f"tab_{name}", use_container_width=True,
                             type="secondary" if st.session_state.active_tab != name else "primary"):
                    st.session_state.active_tab = name
                    st.rerun()
        
        # ---------------------------- ОСНОВНАЯ СТАТИСТИКА ----------------------------
        if st.session_state.active_tab == "Основная статистика":
            if selected_option == "Все регионы":
                total_calls, total_specialists, avg_specialists_total, topic_totals = compute_total_stats(region_master, num_files)
                show_general_stats_plotly(total_calls, total_specialists, avg_specialists_total, topic_totals, num_files)
                region_label = "по всем регионам"
                total_calls_region = total_calls
                subtopic_totals_all = {code: sum(region_master[reg]['subtopic_sums'][code] for reg in region_master) for code in subtopics}
                current_subtopic_sums = subtopic_totals_all
            else:
                region_data = region_master[selected_option]
                show_region_stats_plotly(region_data, selected_option, num_files)
                region_label = f"по региону {selected_option}"
                total_calls_region = region_data['total_calls']
                current_subtopic_sums = region_data['subtopic_sums']
            
            # --- БЛОК ДЕТАЛЬНЫХ ПОДТЕМ ---
            st.markdown("---")
            st.markdown("### Детальная разбивка по подтемам")
            
            section_options = ["Все подтемы"] + list(sections.keys())
            selected_section = st.selectbox("Выберите раздел (или 'Все подтемы'):", section_options, key="subtopic_section")
            
            if selected_section == "Все подтемы":
                target_codes = list(subtopics.keys())
                total_section_calls = None
            else:
                topics_in_section = sections[selected_section]
                target_codes = []
                for code in subtopics:
                    prefix = ".".join(code.split(".")[:2])
                    if any(t.startswith(prefix) for t in topics_in_section):
                        target_codes.append(code)
                total_section_calls = sum(current_subtopic_sums[code] for code in target_codes)
            
            filtered = [(code, current_subtopic_sums[code]) for code in target_codes if current_subtopic_sums[code] > 0]
            if not filtered:
                st.info("Нет обращений по выбранному разделу/подтемам.")
            else:
                filtered.sort(key=lambda x: x[1], reverse=True)
                fig_sub = plot_subtopics_plotly(filtered, total_calls_region, total_section_calls, region_label, selected_section)
                if fig_sub:
                    st.plotly_chart(fig_sub, use_container_width=True)
                
                with st.expander("Показать полную таблицу подтем (все подтемы раздела)"):
                    all_sub_rows = []
                    for code in target_codes:
                        cnt = current_subtopic_sums[code]
                        pct_region = cnt / total_calls_region * 100 if total_calls_region > 0 else 0
                        row = {
                            "Код подтемы": code,
                            "Наименование": subtopics[code]['name'],
                            "Количество": cnt,
                            f"Доля от {region_label}": f"{pct_region:.1f}%"
                        }
                        if total_section_calls is not None and total_section_calls > 0:
                            pct_section = cnt / total_section_calls * 100 if total_section_calls > 0 else 0
                            row["Доля от раздела"] = f"{pct_section:.1f}%"
                        all_sub_rows.append(row)
                    df_all_sub = pd.DataFrame(all_sub_rows)
                    st.dataframe(df_all_sub, use_container_width=True)
                    
                    excel_sub = io.BytesIO()
                    with pd.ExcelWriter(excel_sub, engine='openpyxl') as writer:
                        df_all_sub.to_excel(writer, sheet_name='Подтемы', index=False)
                    excel_sub.seek(0)
                    st.download_button(
                        label="Скачать таблицу подтем (Excel)",
                        data=excel_sub,
                        file_name=f"подтемы_{selected_option}_{selected_section}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key="download_subtopics"
                    )
        
        # ---------------------------- РЕГИОНЫ И ТЕМЫ ----------------------------
        elif st.session_state.active_tab == "Регионы и темы":
            st.markdown(f'<div class="header-with-icon">{chart_svg} Количество обращений по регионам</div>', unsafe_allow_html=True)
            region_stats_list = []
            for reg, data in region_master.items():
                total_calls_reg = data['total_calls']
                total_specialists_sum_reg = data['specialists_sum']
                avg_specialists_reg = total_specialists_sum_reg / num_files if num_files > 0 else 0
                load_per_specialist = total_calls_reg / total_specialists_sum_reg if total_specialists_sum_reg > 0 else 0
                percent = (total_calls_reg / total_calls_all) * 100 if total_calls_all > 0 else 0
                region_stats_list.append({
                    "Регион": reg,
                    "Количество обращений": total_calls_reg,
                    "Нагрузка на специалиста (средняя в день)": round(load_per_specialist, 1),
                    "Среднее количество специалистов": round(avg_specialists_reg, 1),
                    "доля обращений в %": f"{percent:.1f}%"
                })
            df_region_stats = pd.DataFrame(region_stats_list).sort_values("Количество обращений", ascending=False)
            st.dataframe(df_region_stats, use_container_width=True, height=400)
            excel_data = export_excel_regions_table(df_region_stats)
            st.download_button(label="Скачать таблицу регионов (Excel)", data=excel_data, file_name="таблица_регионов.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            
            st.markdown(f'<div class="header-with-icon">{chart_svg} Доля выбранной темы по регионам</div>', unsafe_allow_html=True)
            all_topics = list(groups.keys())
            selected_topic_for_table = st.selectbox("Выберите тему для анализа:", all_topics, key="topic_share_table")
            rows = []
            for reg, data in region_master.items():
                total_calls_reg = data['total_calls']
                topic_calls = data['topic_sums'].get(selected_topic_for_table, 0)
                share = (topic_calls / total_calls_reg * 100) if total_calls_reg > 0 else 0.0
                rows.append({"Регион": reg, "Всего обращений": total_calls_reg, f"Обращений по теме '{selected_topic_for_table}'": topic_calls, "Доля (%)": round(share, 1)})
            df_topic_share = pd.DataFrame(rows).sort_values("Доля (%)", ascending=False)
            st.dataframe(df_topic_share, use_container_width=True, height=400)
            excel_topic = io.BytesIO()
            with pd.ExcelWriter(excel_topic, engine='openpyxl') as writer:
                df_topic_share.to_excel(writer, sheet_name='Доля темы по регионам', index=False)
            excel_topic.seek(0)
            st.download_button(label="Скачать таблицу доли темы (Excel)", data=excel_topic, file_name=f"доля_темы_{selected_topic_for_table}.xlsx")
        
        # ---------------------------- АНОМАЛИИ ----------------------------
        elif st.session_state.active_tab == "Аномалии":
            st.markdown(f'<div class="header-with-icon">{alert_svg} Выявление аномалий (резких отклонений)</div>', unsafe_allow_html=True)
            anomaly_region = selected_option
            if anomaly_region == "Все регионы":
                all_dates = sorted({d['date'] for reg in region_daily.values() for d in reg})
                daily_sums = []
                for date in all_dates:
                    total = 0
                    for reg in region_daily:
                        for d in region_daily[reg]:
                            if d['date'] == date:
                                total += d['calls']
                                break
                    daily_sums.append(total)
                calls_series = daily_sums
                dates_series = all_dates
                title = "Общее количество обращений по всем регионам"
            else:
                data = region_daily.get(anomaly_region, [])
                if data:
                    data_sorted = sorted(data, key=lambda x: x['date'])
                    dates_series = [d['date'] for d in data_sorted]
                    calls_series = [d['calls'] for d in data_sorted]
                    title = f"Обращения в регионе {anomaly_region}"
                else:
                    st.warning(f"Нет данных для региона {anomaly_region}")
                    calls_series = []
                    dates_series = []
            if calls_series:
                method_options = {"zscore": "Z-оценка (стандартное отклонение)", "iqr": "Межквартильный размах (IQR)"}
                method_descriptions = {
                    "zscore": "🔹 **Z-оценка**: считает аномалией точки, отклоняющиеся от среднего более чем на заданное количество стандартных отклонений.",
                    "iqr": "🔹 **Межквартильный размах (IQR)**: определяет аномалии как точки, выходящие за пределы 1.5 × IQR от первого и третьего квартилей."
                }
                selected_method_label = st.selectbox("Метод обнаружения:", list(method_options.values()), key="anomaly_method")
                method = [k for k, v in method_options.items() if v == selected_method_label][0]
                st.info(method_descriptions[method])
                if method == "zscore":
                    threshold = st.slider("Порог (количество стандартных отклонений)", 1.0, 3.0, 2.0, 0.1, key="anomaly_threshold")
                else:
                    threshold = None
                outliers_idx = detect_anomalies(calls_series, method=method, threshold=threshold if method=='zscore' else None)
                outliers_dates = [dates_series[i] for i in outliers_idx]
                outliers_values = [calls_series[i] for i in outliers_idx]
                fig = plot_timeline_plotly(dates_series, calls_series, outliers_dates, outliers_values, title)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                if outliers_idx:
                    st.warning(f"Обнаружены аномалии в следующие дни: {', '.join(outliers_dates)} (значения: {outliers_values})")
                else:
                    st.success("Аномалий не обнаружено.")
                with st.expander("Регионы с обнаруженными аномалиями"):
                    if anomaly_region == "Все регионы":
                        regions_with = []
                        details = {}
                        for reg in region_daily.keys():
                            data = region_daily[reg]
                            if data:
                                data_sorted = sorted(data, key=lambda x: x['date'])
                                dates_reg = [d['date'] for d in data_sorted]
                                calls_reg = [d['calls'] for d in data_sorted]
                                out_idx = detect_anomalies(calls_reg, method=method, threshold=threshold if method=='zscore' else None)
                                if out_idx:
                                    regions_with.append(reg)
                                    details[reg] = {'dates': [dates_reg[i] for i in out_idx], 'values': [calls_reg[i] for i in out_idx]}
                        if regions_with:
                            st.markdown("**Регионы с аномалиями:**")
                            chips_html = "<div style='display: flex; flex-wrap: wrap; gap: 8px;'>" + "".join(f"<div class='anomaly-chip'>{r}</div>" for r in regions_with) + "</div>"
                            st.markdown(chips_html, unsafe_allow_html=True)
                            for reg in regions_with:
                                st.write(f"**{reg}:** аномальные дни: {', '.join(details[reg]['dates'])} (значения: {details[reg]['values']})")
                            excel_anom = export_excel_anomalies(details, anomaly_region, method, threshold)
                            st.download_button(label="Скачать аномалии (Excel)", data=excel_anom, file_name="аномалии_по_регионам.xlsx")
                        else:
                            st.success("Аномалий ни в одном регионе не обнаружено.")
                    else:
                        if outliers_idx:
                            st.info(f"В регионе **{anomaly_region}** обнаружены аномалии в дни: {', '.join(outliers_dates)} (значения: {outliers_values})")
                            excel_anom = export_excel_anomalies({'dates': outliers_dates, 'values': outliers_values}, anomaly_region, method, threshold)
                            st.download_button(label="Скачать аномалии (Excel)", data=excel_anom, file_name=f"аномалии_{anomaly_region}.xlsx")
                        else:
                            st.success(f"В регионе **{anomaly_region}** аномалий не обнаружено.")
                
                # БЛОК: ДАННЫЕ НЕ ПРЕДОСТАВЛЕНЫ
                with st.expander("Данные не предоставлены Регион/Дата"):
                    region_daily_local = st.session_state.get('region_daily', {})
                    if region_daily_local:
                        all_dates_set = set()
                        for days in region_daily_local.values():
                            for d in days:
                                all_dates_set.add(d['date'])
                        all_dates = sorted(all_dates_set)
                        
                        missing_rows = []
                        for reg, days in region_daily_local.items():
                            date_to_calls = {d['date']: d['calls'] for d in days}
                            missing_dates = []
                            for date in all_dates:
                                if date not in date_to_calls or date_to_calls[date] == 0:
                                    missing_dates.append(date)
                            if missing_dates:
                                missing_rows.append({
                                    "Регион": reg,
                                    "Даты без данных": ", ".join(missing_dates),
                                    "Количество дней без данных": len(missing_dates)
                                })
                        
                        if missing_rows:
                            df_missing = pd.DataFrame(missing_rows)
                            st.dataframe(df_missing, use_container_width=True)
                            
                            excel_missing = io.BytesIO()
                            with pd.ExcelWriter(excel_missing, engine='openpyxl') as writer:
                                df_missing.to_excel(writer, sheet_name='Пропуски данных', index=False)
                            excel_missing.seek(0)
                            st.download_button(
                                label="Скачать таблицу пропусков (Excel)",
                                data=excel_missing,
                                file_name="пропуски_данных.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                        else:
                            st.success("Нет регионов с пропущенными данными за анализируемый период.")
                    else:
                        st.info("Нет данных о ежедневной динамике.")
        
        # ---------------------------- ЭКСПОРТ ----------------------------
        elif st.session_state.active_tab == "Экспорт":
            st.markdown(f'<div class="header-with-icon">{paperclip_svg} Экспорт отчёта</div>', unsafe_allow_html=True)
            col_exp1, col_exp2 = st.columns(2)
            with col_exp1:
                if st.button("Сохранить отчёт в Excel", key="btn_excel"):
                    if selected_option == "Все регионы":
                        excel_data = export_excel_general(region_master, total_calls_all, avg_specialists, num_files, total_specialists_all)
                        file_name = "отчет_обращений_все_регионы.xlsx"
                    else:
                        excel_data = export_excel_region(selected_option, region_master[selected_option], num_files)
                        file_name = f"отчет_обращений_{selected_option}.xlsx"
                    st.download_button(label="Нажмите для скачивания", data=excel_data, file_name=file_name, mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="excel_download_final")
            with col_exp2:
                if st.button("Сохранить отчёт в HTML (PDF)", key="btn_html"):
                    if selected_option == "Все регионы":
                        html_data = export_html_general(region_master, total_calls_all, avg_specialists, num_files, total_specialists_all)
                        file_name = "отчет_обращений_все_регионы.html"
                    else:
                        html_data = export_html_region(selected_option, region_master[selected_option], num_files)
                        file_name = f"отчет_обращений_{selected_option}.html"
                    st.download_button(label="Нажмите для скачивания", data=html_data, file_name=file_name, mime="text/html", key="html_download_final")

if __name__ == "__main__":
    main()
