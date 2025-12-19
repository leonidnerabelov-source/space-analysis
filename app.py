from flask import Flask, render_template
from analysis import analyze_space_data  # Импортируем из другого файла
import os

app = Flask(__name__)

@app.route('/')
@app.route('/index')
def index():
    """
    Главная страница сайта
    """
    try:
        # Получаем данные из функции анализа
        analysis_data = analyze_space_data()
        return render_template('index.html', **analysis_data)
    except Exception as e:
        # В случае ошибки показываем сообщение
        error_message = str(e)
        return f"""
        <html>
        <head><title>Ошибка</title></head>
        <body>
            <h1>Произошла ошибка</h1>
            <p>{error_message}</p>
            <p>Убедитесь, что файл 'Информатика.csv' находится в папке 'data/'</p>
        </body>
        </html>
        """

if __name__ == '__main__':
    # Для Render: берем порт из переменной окружения
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)