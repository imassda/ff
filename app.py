# app.py
from flask import Flask
from flask_socketio import SocketIO, emit
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'replace-me-with-secure-key')

# Разрешаем CORS для статического фронтенда (Netlify). В продакшне лучше ограничить origin.
socketio = SocketIO(app, cors_allowed_origins="*")

# Глобальный счётчик (in-memory). При масштабировании на несколько экземпляров
# нужно использовать общую БД/Redis для консистентности.
counter = 0
connected_users = 0

@socketio.on('connect')
def on_connect():
    global connected_users, counter
    connected_users += 1
    # При подключении отправляем текущий счёт и число онлайн
    emit('counter_update', {'count': counter})
    socketio.emit('users_update', {'users': connected_users})

@socketio.on('disconnect')
def on_disconnect():
    global connected_users
    connected_users = max(0, connected_users - 1)
    socketio.emit('users_update', {'users': connected_users})

@socketio.on('increment')
def on_increment(data=None):
    global counter
    counter += 1
    # Рассылаем новое значение всем
    socketio.emit('counter_update', {'count': counter})

@socketio.on('decrement')
def on_decrement(data=None):
    global counter
    counter -= 1
    socketio.emit('counter_update', {'count': counter})

@socketio.on('reset')
def on_reset(data=None):
    global counter
    counter = 0
    socketio.emit('counter_update', {'count': counter})

if __name__ == '__main__':
    # Для локального запуска (dev). На Render мы запустим через gunicorn.
    socketio.run(app, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
