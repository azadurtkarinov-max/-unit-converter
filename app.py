import math
from flask import Flask, render_template, request

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4096
OPTIONS = {
    'km': ('Километры → метры', 'км', 'м', 1000, 0),
    'm': ('Метры → километры', 'м', 'км', .001, 0),
    'kg': ('Килограммы → граммы', 'кг', 'г', 1000, 0),
    'g': ('Граммы → килограммы', 'г', 'кг', .001, 0),
    'c': ('Цельсий → Фаренгейт', '°C', '°F', 1.8, 32),
    'f': ('Фаренгейт → Цельсий', '°F', '°C', 5/9, -32*5/9),
    'h': ('Часы → минуты', 'ч', 'мин', 60, 0),
    'min': ('Минуты → секунды', 'мин', 'с', 60, 0),
}

def convert(value, unit):
    number = float(value.replace(',', '.'))
    if not math.isfinite(number) or abs(number) > 1e12 or unit not in OPTIONS:
        raise ValueError('Некорректные данные')
    _, source, target, factor, offset = OPTIONS[unit]
    return f'{number:.12g} {source} = {number * factor + offset:.12g} {target}'

@app.route('/', methods=['GET', 'POST'])
def index():
    value, unit, result, error = '', 'km', None, None
    if request.method == 'POST':
        value = request.form.get('value', '')
        unit = request.form.get('unit', '')
        try:
            result = convert(value, unit)
        except (ValueError, OverflowError):
            error = 'Введите корректное число (до 10¹² по модулю) и выберите единицы.'
    return render_template('index.html', options=OPTIONS, value=value, unit=unit, result=result, error=error)

@app.after_request
def security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    return response

if __name__ == '__main__':
    app.run(debug=False)
