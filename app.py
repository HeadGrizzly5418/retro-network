# app.py - Ретро Соцсеть с видеосвязью, файлами и статусами

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, send_from_directory, session, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length
from datetime import datetime, timezone
import os
import uuid

# --- НАСТРОЙКИ ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'YOUR_VERY_SECRET_KEY_CHANGE_ME_12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600
app.config['WTF_CSRF_ENABLED'] = True
app.config['WTF_CSRF_TIME_LIMIT'] = None
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf', 'doc', 'docx', 'txt', 'mp3', 'mp4', 'webm', 'zip', 'rar', 'ogg'}
app.config['VIDEO_MESSAGE_MAX_SIZE'] = 10 * 1024 * 1024  # 10 MB для видеокружков

db = SQLAlchemy(app)
login_manager = LoginManager()
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.session_protection = 'strong'

# --- МОДЕЛИ ---
class User(db.Model, UserMixin):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    bio = db.Column(db.String(200), nullable=True)
    avatar = db.Column(db.String(200), default='default.png')
    status = db.Column(db.String(50), default='offline')
    last_seen = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_friends(self):
        friends = []
        sent = Friendship.query.filter_by(requester_id=self.id, is_pending=False, is_rejected=False).all()
        received = Friendship.query.filter_by(receiver_id=self.id, is_pending=False, is_rejected=False).all()
        for f in sent:
            user = db.session.get(User, f.receiver_id)
            if user: friends.append(user)
        for f in received:
            user = db.session.get(User, f.requester_id)
            if user: friends.append(user)
        return friends


class Friendship(db.Model):
    __tablename__ = 'friendship'
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_pending = db.Column(db.Boolean, default=True)
    is_rejected = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Chat(db.Model):
    __tablename__ = 'chat'
    id = db.Column(db.Integer, primary_key=True)
    user1_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def get_other_user(self, user_id):
        other_id = self.user2_id if self.user1_id == user_id else self.user1_id
        return db.session.get(User, other_id)


class Message(db.Model):
    __tablename__ = 'message'
    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.Integer, db.ForeignKey('chat.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=True)
    file_url = db.Column(db.String(500), nullable=True)
    file_name = db.Column(db.String(200), nullable=True)
    file_type = db.Column(db.String(50), nullable=True)
    is_video_message = db.Column(db.Boolean, default=False)
    is_voice_message = db.Column(db.Boolean, default=False)  # Голосовое сообщение
    audio_duration = db.Column(db.Integer, default=0)  # Длительность в секундах
    is_read = db.Column(db.Boolean, default=False)
    is_delivered = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


@login_manager.user_loader
def load_user(user_id):
    if user_id is not None:
        return db.session.get(User, int(user_id))
    return None


# --- ФОРМЫ ---
class RegistrationForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    confirm_password = PasswordField('Подтвердите пароль', validators=[DataRequired(), EqualTo('password')])
    bio = StringField('О себе', validators=[Length(max=200)])
    submit = SubmitField('Зарегистрироваться')


class LoginForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')


# --- МАРШРУТЫ ---
@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    return render_template('index.html')


@app.route("/home")
@login_required
def home():
    friends = current_user.get_friends()
    pending_requests = Friendship.query.filter_by(receiver_id=current_user.id, is_pending=True).all()
    pending_users = [db.session.get(User, r.requester_id) for r in pending_requests if db.session.get(User, r.requester_id)]
    return render_template('home.html', user=current_user, friends=friends, pending_requests=pending_users)


@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Этот email уже занят.', 'danger')
            return render_template('register.html', form=form)
        if User.query.filter_by(username=form.username.data).first():
            flash('Это имя уже занято.', 'danger')
            return render_template('register.html', form=form)
        user = User(username=form.username.data, email=form.email.data, bio=form.bio.data or '')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Регистрация успешна! Войдите.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            session.clear()
            login_user(user, remember=False)
            user.status = 'online'
            user.last_seen = datetime.now(timezone.utc)
            db.session.commit()
            flash('Успешный вход!', 'success')
            return redirect(url_for('home'))
        flash('Неверные данные.', 'danger')
    return render_template('login.html', form=form)


@app.route("/logout")
@login_required
def logout():
    current_user.status = 'offline'
    current_user.last_seen = datetime.now(timezone.utc)
    db.session.commit()
    logout_user()
    session.clear()
    response = make_response(redirect(url_for('index')))
    response.delete_cookie('session')
    response.set_cookie('session', '', expires=0)
    flash('Вы вышли.', 'success')
    return response


@app.route("/search")
@login_required
def search():
    query = request.args.get('q', '')
    users = User.query.filter(User.username.ilike(f'%{query}%'), User.id != current_user.id).all() if query else []
    return render_template('search.html', users=users, query=query)


# --- ДРУЗЬЯ ---
@app.route("/friends/add/<username>", methods=['POST'])
@login_required
def add_friend(username):
    target = User.query.filter_by(username=username).first()
    if not target:
        flash('Пользователь не найден.', 'danger')
        return redirect(url_for('search'))
    if target.id == current_user.id:
        flash('Нельзя добавить себя.', 'warning')
        return redirect(url_for('search'))
    existing = Friendship.query.filter(
        ((Friendship.requester_id == current_user.id) & (Friendship.receiver_id == target.id)) |
        ((Friendship.requester_id == target.id) & (Friendship.receiver_id == current_user.id))
    ).first()
    if existing:
        if existing.is_pending: flash('Запрос уже отправлен.', 'warning')
        elif not existing.is_rejected: flash('Уже друзья!', 'info')
        else: flash('Запрос был отклонен.', 'warning')
        return redirect(url_for('search'))
    friendship = Friendship(requester_id=current_user.id, receiver_id=target.id)
    db.session.add(friendship)
    db.session.commit()
    flash(f'Запрос отправлен {username}!', 'success')
    return redirect(url_for('search'))


@app.route("/friends/accept/<int:user_id>", methods=['POST'])
@login_required
def accept_friendship(user_id):
    friendship = Friendship.query.filter_by(requester_id=user_id, receiver_id=current_user.id, is_pending=True).first()
    if friendship:
        friendship.is_pending = False
        db.session.commit()
        flash('Друг добавлен!', 'success')
    else:
        flash('Запрос не найден.', 'danger')
    return redirect(url_for('home'))


@app.route("/friends/reject/<int:user_id>", methods=['POST'])
@login_required
def reject_friendship(user_id):
    friendship = Friendship.query.filter_by(requester_id=user_id, receiver_id=current_user.id, is_pending=True).first()
    if friendship:
        friendship.is_pending = False
        friendship.is_rejected = True
        db.session.commit()
        flash('Запрос отклонен.', 'warning')
    return redirect(url_for('home'))


# --- ЧАТЫ ---
@app.route("/chat/<int:user_id>")
@login_required
def chat(user_id):
    other_user = db.session.get(User, user_id)
    if not other_user:
        flash('Пользователь не найден.', 'danger')
        return redirect(url_for('home'))
    if other_user.id == current_user.id:
        flash('Нельзя чатить с собой.', 'warning')
        return redirect(url_for('home'))
    chat = Chat.query.filter(
        ((Chat.user1_id == current_user.id) & (Chat.user2_id == other_user.id)) |
        ((Chat.user1_id == other_user.id) & (Chat.user2_id == current_user.id))
    ).first()
    if not chat:
        chat = Chat(user1_id=current_user.id, user2_id=other_user.id)
        db.session.add(chat)
        db.session.commit()
    messages = Message.query.filter_by(chat_id=chat.id).order_by(Message.created_at).all()
    return render_template('chat.html', chat=chat, other_user=other_user, messages=messages)


@app.route("/api/send_message", methods=['POST'])
@login_required
def send_message():
    data = request.json
    chat_id = data.get('chat_id')
    content = data.get('content', '').strip()
    if not content or not chat_id:
        return {'error': 'Missing data'}, 400
    chat = db.session.get(Chat, chat_id)
    if not chat or (chat.user1_id != current_user.id and chat.user2_id != current_user.id):
        return {'error': 'Access denied'}, 403
    message = Message(chat_id=chat_id, sender_id=current_user.id, content=content)
    db.session.add(message)
    db.session.commit()
    other_user_id = chat.user2_id if chat.user1_id == current_user.id else chat.user1_id
    socketio.emit('new_message_notification', {
        'message_id': message.id,
        'chat_id': chat_id,
        'sender_id': current_user.id,
        'sender_name': current_user.username
    }, room=f'user_{other_user_id}')
    return {
        'id': message.id,
        'content': message.content,
        'sender_id': message.sender_id,
        'created_at': message.created_at.strftime('%H:%M'),
        'is_read': message.is_read,
        'is_delivered': message.is_delivered
    }


@app.route("/api/messages/<int:chat_id>")
@login_required
def get_messages(chat_id):
    chat = db.session.get(Chat, chat_id)
    if not chat or (chat.user1_id != current_user.id and chat.user2_id != current_user.id):
        return {'error': 'Access denied'}, 403
    messages = Message.query.filter_by(chat_id=chat_id).order_by(Message.created_at).all()
    return {
        'messages': [{
            'id': m.id,
            'content': m.content,
            'sender_id': m.sender_id,
            'created_at': m.created_at.strftime('%H:%M'),
            'file_url': m.file_url,
            'file_name': m.file_name,
            'file_type': m.file_type,
            'is_read': m.is_read,
            'is_delivered': m.is_delivered,
            'is_video_message': m.is_video_message,
            'is_voice_message': m.is_voice_message,
            'audio_duration': m.audio_duration
        } for m in messages]
    }


@app.route("/api/messages/mark_read/<int:chat_id>", methods=['POST'])
@login_required
def mark_read(chat_id):
    chat = db.session.get(Chat, chat_id)
    if not chat or (chat.user1_id != current_user.id and chat.user2_id != current_user.id):
        return {'error': 'Access denied'}, 403
    unread = Message.query.filter_by(chat_id=chat_id, is_read=False).filter(Message.sender_id != current_user.id).all()
    for msg in unread:
        msg.is_read = True
        msg.is_delivered = True
        socketio.emit('message_read', {'message_id': msg.id}, room=f'user_{msg.sender_id}')
    db.session.commit()
    return {'success': True, 'count': len(unread)}


# --- ФАЙЛЫ ---
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext in {'png', 'jpg', 'jpeg', 'gif', 'webp'}: return 'image'
    elif ext in {'mp4', 'webm'}: return 'video'
    elif ext in {'mp3', 'wav', 'ogg'}: return 'audio'
    return 'document'


@app.route("/api/upload_file", methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        return {'error': 'No file'}, 400
    file = request.files['file']
    chat_id = request.form.get('chat_id')
    is_video_message = request.form.get('is_video_message', 'false') == 'true'
    
    if not file or not chat_id or file.filename == '':
        return {'error': 'Missing data'}, 400
    if not allowed_file(file.filename):
        return {'error': 'File type not allowed'}, 400
    
    chat = db.session.get(Chat, int(chat_id))
    if not chat or (chat.user1_id != current_user.id and chat.user2_id != current_user.id):
        return {'error': 'Access denied'}, 403
    
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    upload_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
    os.makedirs(upload_folder, exist_ok=True)
    file.save(os.path.join(upload_folder, filename))
    
    file_type = get_file_type(file.filename)
    is_voice_message = request.form.get('is_voice_message', 'false') == 'true'
    
    if is_video_message:
        file_type = 'video_message'
    elif is_voice_message:
        file_type = 'voice_message'
    
    original_name = secure_filename(file.filename)
    duration = int(request.form.get('duration', 0))
    
    message = Message(
        chat_id=int(chat_id),
        sender_id=current_user.id,
        file_url=f'/static/uploads/{filename}',
        file_name=original_name,
        file_type=file_type,
        is_video_message=is_video_message,
        is_voice_message=is_voice_message,
        audio_duration=duration
    )
    db.session.add(message)
    db.session.commit()
    
    return {
        'id': message.id,
        'file_url': message.file_url,
        'file_name': message.file_name,
        'file_type': message.file_type,
        'sender_id': message.sender_id,
        'created_at': message.created_at.strftime('%H:%M'),
        'is_video_message': message.is_video_message,
        'is_voice_message': message.is_voice_message,
        'audio_duration': message.audio_duration
    }


@app.route("/profile")
@login_required
def profile():
    return render_template('profile.html', user=current_user)


@app.route("/chats")
@login_required
def chats_list():
    chats = Chat.query.filter((Chat.user1_id == current_user.id) | (Chat.user2_id == current_user.id)).order_by(Chat.created_at.desc()).all()
    chat_list = []
    for chat in chats:
        other_user = chat.get_other_user(current_user.id)
        last_message = Message.query.filter_by(chat_id=chat.id).order_by(Message.created_at.desc()).first()
        unread_count = Message.query.filter_by(chat_id=chat.id, is_read=False).filter(Message.sender_id != current_user.id).count()
        if other_user:
            chat_list.append({'chat': chat, 'other_user': other_user, 'last_message': last_message, 'unread_count': unread_count})
    return render_template('chats.html', chat_list=chat_list)


@app.route("/profile/edit", methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.bio = request.form.get('bio', '')[:200]
        db.session.commit()
        flash('Профиль обновлен!', 'success')
        return redirect(url_for('profile'))
    return render_template('edit_profile.html', user=current_user)


# --- PWA ---
@app.route('/manifest.json')
def manifest():
    return send_from_directory('static', 'manifest.json')

@app.route('/sw.js')
def service_worker():
    return send_from_directory('static', 'sw.js', mimetype='application/javascript')


# --- SOCKET.IO ---
@socketio.on('connect')
def on_connect():
    if current_user.is_authenticated:
        join_room(f'user_{current_user.id}')
        current_user.status = 'online'
        current_user.last_seen = datetime.now(timezone.utc)
        db.session.commit()

@socketio.on('disconnect')
def on_disconnect():
    if current_user.is_authenticated:
        current_user.status = 'offline'
        current_user.last_seen = datetime.now(timezone.utc)
        db.session.commit()

@socketio.on('call_user')
def on_call_user(data):
    target_user_id = data.get('target_user_id')
    call_type = data.get('call_type', 'video')
    if target_user_id:
        emit('incoming_call', {'caller_id': current_user.id, 'caller_name': current_user.username, 'call_type': call_type}, room=f'user_{target_user_id}')

@socketio.on('accept_call')
def on_accept_call(data):
    caller_id = data.get('caller_id')
    emit('call_accepted', {'accepter_id': current_user.id, 'accepter_name': current_user.username}, room=f'user_{caller_id}')

@socketio.on('reject_call')
def on_reject_call(data):
    caller_id = data.get('caller_id')
    emit('call_rejected', {'rejecter_id': current_user.id}, room=f'user_{caller_id}')

@socketio.on('end_call')
def on_end_call(data):
    target_user_id = data.get('target_user_id')
    emit('call_ended', {}, room=f'user_{target_user_id}')

@socketio.on('webrtc_offer')
def on_webrtc_offer(data):
    target_user_id = data.get('target_user_id')
    offer = data.get('offer')
    emit('webrtc_offer', {'sender_id': current_user.id, 'offer': offer}, room=f'user_{target_user_id}')

@socketio.on('webrtc_answer')
def on_webrtc_answer(data):
    target_user_id = data.get('target_user_id')
    answer = data.get('answer')
    emit('webrtc_answer', {'sender_id': current_user.id, 'answer': answer}, room=f'user_{target_user_id}')

@socketio.on('webrtc_ice_candidate')
def on_webrtc_ice_candidate(data):
    target_user_id = data.get('target_user_id')
    candidate = data.get('candidate')
    emit('webrtc_ice_candidate', {'sender_id': current_user.id, 'candidate': candidate}, room=f'user_{target_user_id}')


# --- ЗАПУСК ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("\n" + "="*50)
    print("🎮 РЕТРО СЕТЬ ЗАПУЩЕНА!")
    print("="*50)
    print("📹 Видеосвязь: ✓")
    print("📁 Отправка файлов: ✓")
    print("✅ Статусы сообщений: ✓")
    print("http://127.0.0.1:5000")
    print("="*50 + "\n")
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)
