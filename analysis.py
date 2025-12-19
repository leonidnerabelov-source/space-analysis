import pandas as pd
import matplotlib

matplotlib.use('Agg')  # Важно для работы без GUI
import matplotlib.pyplot as plt
import numpy as np
import io
import base64
import os  # Добавил для работы с путями


def analyze_space_data():
    """
    Основная функция анализа космических запусков
    Возвращает словарь с данными для отображения
    """
    # Ищем CSV файл в разных местах
    csv_path = None
    possible_paths = [
        'data/Информатика.csv',  # В папке data
        'Информатика.csv',  # В текущей папке
        os.path.join(os.path.dirname(__file__), 'data', 'Информатика.csv'),
        os.path.join(os.path.dirname(__file__), 'Информатика.csv'),
    ]

    for path in possible_paths:
        if os.path.exists(path):
            csv_path = path
            print(f"✅ CSV файл найден: {path}")
            break

    if csv_path is None:
        raise FileNotFoundError(
            "Файл 'Информатика.csv' не найден! "
            "Разместите файл в папке 'data/' рядом с app.py"
        )

    # Загружаем данные
    df = pd.read_csv(csv_path, delimiter=';', encoding='windows-1251')
    df['Datum'] = pd.to_datetime(df['Datum'], errors='coerce')
    df['Year'] = df['Datum'].dt.year

    def fig_to_base64(fig):
        img = io.BytesIO()
        fig.savefig(img, format='png', bbox_inches='tight', dpi=100)
        img.seek(0)
        return base64.b64encode(img.getvalue()).decode()

    total_launches = len(df)
    successful_launches = (df['Status Mission'] == 'Success').sum()
    success_rate = (successful_launches / total_launches) * 100
    failed_launches = total_launches - successful_launches

    # График 1: Запуски по годам
    fig1, ax1 = plt.subplots(figsize=(10, 5))
    launches_by_year = df['Year'].value_counts().sort_index()
    ax1.plot(launches_by_year.index, launches_by_year.values, marker='o', linewidth=2, color='#2196F3')
    ax1.set_title('Количество космических запусков по годам', fontweight='bold')
    ax1.set_xlabel('Год')
    ax1.set_ylabel('Количество запусков')
    ax1.grid(True, alpha=0.3)
    launches_chart = fig_to_base64(fig1)
    plt.close(fig1)

    # График 2: Успешность
    fig2, ax2 = plt.subplots(figsize=(8, 6))
    labels = ['Успешные', 'Неуспешные']
    sizes = [successful_launches, failed_launches]
    colors = ['#4CAF50', '#F44336']
    ax2.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
    ax2.set_title('Распределение успешных и неуспешных запусков', fontweight='bold')
    success_pie = fig_to_base64(fig2)
    plt.close(fig2)

    # Топ-5 локаций
    top_locations = df['Location'].value_counts().head(5).to_dict()

    # Функция для определения страны
    def extract_country(location):
        location_str = str(location).lower()
        if any(x in location_str for x in ['usa', 'florida', 'california', 'texas']):
            return 'USA'
        elif 'china' in location_str:
            return 'China'
        elif any(x in location_str for x in ['russia', 'baikonur', 'plesetsk']):
            return 'Russia'
        elif 'kazakhstan' in location_str:
            return 'Kazakhstan'
        elif 'japan' in location_str:
            return 'Japan'
        elif 'india' in location_str:
            return 'India'
        elif any(x in location_str for x in ['france', 'french guiana']):
            return 'France'
        elif 'new zealand' in location_str:
            return 'New Zealand'
        elif 'iran' in location_str:
            return 'Iran'
        elif any(x in location_str for x in ['north korea', 'korea']):
            return 'North Korea'
        elif 'israel' in location_str:
            return 'Israel'
        else:
            return 'Other'

    df['Country'] = df['Location'].apply(extract_country)

    # График 3: Страны
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    country_data = df['Country'].value_counts().head(8)
    ax3.bar(country_data.index, country_data.values, color='skyblue')
    ax3.set_title('Количество запусков по странам', fontweight='bold')
    ax3.set_xlabel('Страна')
    ax3.set_ylabel('Количество запусков')
    plt.xticks(rotation=45)
    countries_chart = fig_to_base64(fig3)
    plt.close(fig3)

    # График 4: Ракеты
    fig4, ax4 = plt.subplots(figsize=(10, 8))
    rocket_types = df['Rocket'].value_counts().head(8)
    colors = plt.cm.Set3(np.linspace(0, 1, len(rocket_types)))
    ax4.pie(rocket_types.values, labels=rocket_types.index, autopct='%1.1f%%', startangle=90, colors=colors)
    ax4.set_title('Топ самых используемых типов ракет-носителей', fontweight='bold')
    rockets_chart = fig_to_base64(fig4)
    plt.close(fig4)

    # График 5: Успешность по годам
    fig5, ax5 = plt.subplots(figsize=(10, 5))
    yearly_success = df.groupby('Year')['Status Mission'].apply(
        lambda x: (x == 'Success').mean() * 100
    )
    ax5.plot(yearly_success.index, yearly_success.values, marker='o', linewidth=2, color='#2196F3')
    ax5.set_title('Процент успешных запусков по годам', fontweight='bold')
    ax5.set_xlabel('Год')
    ax5.set_ylabel('Процент успешности (%)')
    ax5.grid(True, alpha=0.3)
    ax5.axhline(y=success_rate, color='red', linestyle='--', alpha=0.7, label=f'Среднее: {success_rate:.1f}%')
    ax5.legend()
    yearly_success_chart = fig_to_base64(fig5)
    plt.close(fig5)

    return {
        'total_launches': total_launches,
        'successful_launches': successful_launches,
        'failed_launches': failed_launches,
        'success_rate': round(success_rate, 2),
        'launches_chart': launches_chart,
        'success_pie': success_pie,
        'top_locations': top_locations,
        'countries_chart': countries_chart,
        'rockets_chart': rockets_chart,
        'yearly_success_chart': yearly_success_chart,
        'period': f"{df['Year'].min()} - {df['Year'].max()}",
        'unique_rockets': df['Rocket'].nunique(),
        'unique_companies': df['Company Name'].nunique(),
        'unique_locations': df['Location'].nunique()
    }