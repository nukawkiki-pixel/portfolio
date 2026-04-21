from flask import Flask, render_template, url_for, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'secretkey' 
db = SQLAlchemy(app)

system_descriptions = {
    'VISY (АСКУТП) ГРНЗ': 'Автоматизированная система контроля и управления транспортным потоком',
    'VISY(Весогабарит)': 'Система весогабаритного контроля',
    'АСРК': 'Автоматизированная система расчета количества',
    'ИБП': 'Источники бесперебойного питания',
    'ИДК': 'Интеллектуальный датчик контроля',
    'Кондиционирование': 'Система кондиционирования воздуха',
    'Орг. техника': 'Оргтехника: принтеры, сканеры, МФУ',
    'Серверное оборудование': 'Серверы и хранилища данных',
    'СИК': 'Система инженерного контроля',
    'СКС': 'Структурированная кабельная система',
    
    # GPS TRANS ASIA
    'АСКДТС СКУД': 'Автоматизированная система контроля дорожного транспорта',
    'АСО': 'Автоматическая система оповещения',
    'Видеонаблюдение': 'Система видеонаблюдения',
    'Дезинфекция Вирстон': 'Система дезинфекции Вирстон',
    'Дисплеи NEC': 'Информационные дисплеи NEC',
    'ПС': 'Пожарная сигнализация',
    'СДД': 'Система диспетчеризации данных',
    'Тепловизоры': 'Система тепловизионного контроля',
}



class Article(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer = db.Column(db.String(200), nullable=False)
    executor = db.Column(db.String(200), nullable=False)
    object_name = db.Column(db.String(200), nullable=False)
    montaj = db.Column(db.String(200), nullable=False)
    object = db.Column(db.String(200), nullable=False)
    system = db.Column(db.String(200), nullable=True)
    company = db.Column(db.String(200), nullable=False)
    plan = db.Column(db.Text, nullable=True)
    completed_work = db.Column(db.Text, nullable=True)
    materials = db.Column(db.Text, nullable=True)
    hours = db.Column(db.Integer, nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    date = db.Column(db.Date, nullable=False)
    act_number = db.Column(db.String(50), nullable=True)
    executor_name = db.Column(db.String(200), nullable=True)
    customer_signature = db.Column(db.String(200), nullable=True)
    executor_signature = db.Column(db.String(200), nullable=True)
    state_service_signature = db.Column(db.String(200), nullable=True)
    subcontractor_signature = db.Column(db.String(200), nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    maintenance_logs = db.relationship(
        'MaintenanceLog',
        backref='article',
        cascade='all, delete-orphan',
        lazy=True
    )

class MaintenanceLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)
    customer = db.Column(db.String(200), nullable=False)
    executor = db.Column(db.String(200), nullable=False)
    object_name = db.Column(db.String(200), nullable=False)
    system = db.Column(db.String(200), nullable=True)
    jurnalobs = db.Column(db.String(200), nullable=False)
    task_type = db.Column(db.String(100), nullable=False)
    work_name = db.Column(db.Text, nullable=False)
    materials_used = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(50), nullable=False, default="Выполнено")
    comments = db.Column(db.Text, nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)


    def __repr__(self):
        return f'<Article {self.id}>'

@app.route('/')
@app.route('/home')
def index():
    return render_template("index.html")

@app.route('/posts/<int:id>')
def posts_detail(id):
    article = Article.query.get(id) 
    return render_template("post_detail.html", article=article) 

@app.route('/posts/<int:id>/del', methods=['POST'])
def posts_delete(id):
    article = Article.query.get_or_404(id)
    

    db.session.delete(article)
    db.session.commit()
    return redirect('/')

@app.route('/system_detail/<system>')
def system_detail(system):
    # Получаем все акты для данной системы
    articles = db.session.query(Article).filter(Article.system == system).all()
    
    # Отправляем список актов в шаблон
    return render_template('system_detail.html', system=system, articles=articles)

@app.route('/article_detail/<system>')
def article_detail(system):
    # Логика для другого набора систем, например
    # Можно делать то же самое, что и в маршруте system_detail
    articles = db.session.query(Article).filter(Article.system == system).all()
    
    return render_template('article_detail.html', system=system, articles=articles)

@app.route('/journalit/<system>', endpoint='journalit')
def journalit(system):
    articles = db.session.query(Article).filter(Article.system == system).all()
    description = system_descriptions.get(system, "Описание отсутствует")
    return render_template('journalit.html', system=system, description=description, articles=articles)


@app.route('/journalgps/<system>',endpoint='journalgps')
def journalgps(system):
    # Получаем все записи для указанной системы
    articles = db.session.query(Article).filter(Article.system == system).all()
    return render_template('journalgps.html', system=system, articles=articles)






# Форма для создания статьи
class ArticleForm(FlaskForm):
    customer = StringField('Заказчик', validators=[DataRequired()])
    executor = StringField('Исполнитель', validators=[DataRequired()])
    object_name = StringField('Объект', validators=[DataRequired()])
    montaj = StringField('Монтаж', validators=[DataRequired()])
    jurnalobs = StringField('Журнал середина', validators=[DataRequired()])
    object = StringField('Объект', validators=[DataRequired()])
    system = SelectField('Система', choices=[('VISY ГРНЗ', 'VISY ГРНЗ'),
                                            ('VISY Весогабарит', 'VISY Весогабарит'),
                                            ('АСРК', 'АСРК'),
                                            ('ИБП', 'ИБП'),
                                            ('ИДК', 'ИДК'),
                                            ('Кондиционирование', 'Кондиционирование'),
                                            ('Орг. техника', 'Орг. техника'),
                                            ('Серверное оборудование', 'Серверное оборудование'),
                                            ('СИК', 'СИК'),
                                            ('СКС', 'СКС'),
                                            ('АСКДТС СКУД', 'АСКДТС СКУД'),
                                            ('АСО', 'АСО'),
                                            ('Видеонаблюдение', 'Видеонаблюдение'),
                                            ('Дезинфекция Вирстон', 'Дезинфекция Вирстон'),
                                            ('Дисплеи NEC', 'Дисплеи NEC'),
                                            ('ПС', 'ПС'),
                                            ('СДД', 'СДД'),
                                            ('Тепловизоры', 'Тепловизоры')], validators=[DataRequired()])
    plan = TextAreaField('План работы')
    completed_work = TextAreaField('Выполненная работа')
    materials = TextAreaField('Использованные материалы')
    hours = StringField('Человеко-часы', validators=[DataRequired()])
    start_time = StringField('Время начала', validators=[DataRequired()])
    end_time = StringField('Время окончания', validators=[DataRequired()])
    date = StringField('Дата', validators=[DataRequired()])
    act_number = StringField('Номер акта')
    executor_name = StringField('Ф.И.О. исполнителя')
    customer_signature = StringField('Подпись заказчика')
    executor_signature = StringField('Подпись исполнителя')
    state_service_signature = StringField('Подпись представителя службы')
    subcontractor_signature = StringField('Выбирание gPS TRANS ASIA')
    submit = SubmitField('Сохранить')

# Маршрут для отображения всех актов
@app.route('/posts')
def posts():
    articles = Article.query.order_by(Article.date.desc()).all()
    return render_template('posts.html', articles=articles)

@app.route('/about')
def about():
    return render_template("about.html")

# @app.route('/create')
# def create():
#     system = request.args.get('system')
#     executor = request.args.get('executor')  # можно сразу или задать ниже

#     return render_template(
#         'create.html',
#         system=system,
#         executor=executor
#     )

@app.route('/acts/<system>')
def acts_by_system(system):
    q = request.args.get('q', '').strip()
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    query = Article.query.filter(Article.system == system)

    if q:
        query = query.filter(
            Article.used_materials.ilike(f"%{q}%")
        )

    if date_from:
        query = query.filter(
            Article.date >= datetime.strptime(date_from, '%Y-%m-%d')
        )

    if date_to:
        query = query.filter(
            Article.date <= datetime.strptime(date_to, '%Y-%m-%d')
        )

    articles = query.order_by(Article.date.desc()).all()

    return render_template(
        'acts.html',
        system=system,
        articles=articles
    )




# Маршрут для создания нового акта
from sqlalchemy import cast, Integer

@app.route('/create', methods=['POST', 'GET'])
def create():

    # ---------- АВТОНОМЕР АКТА ----------
    last_article = (
        Article.query
        .filter(Article.act_number != None)
        .order_by(cast(Article.act_number, Integer).desc())
        .first()
    )

    if last_article and last_article.act_number.isdigit():
        next_act_number = str(int(last_article.act_number) + 1)
    else:
        next_act_number = "1"

    # ---------- СОХРАНЕНИЕ ----------
    if request.method == "POST":
        customer = request.form['customer']
        executor = request.form['executor']
        object_name = request.form['object_name']
        montaj = request.form['montaj']
        jurnalobs = request.form.get('jurnalobs', '')
        object = request.form['object']
        system = request.form.get('system')
        company = request.form.get('company')
        plan = request.form.get('plan')
        completed_work = request.form.get('completed_work')
        materials = request.form.get('materials')
        hours = int(request.form.get('hours', 0) or 0)
        start_time = datetime.strptime(request.form['start_time'], '%Y-%m-%dT%H:%M')
        end_time = datetime.strptime(request.form['end_time'], '%Y-%m-%dT%H:%M')
        date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()

        executor_name = request.form.get('executor_name')
        customer_signature = request.form.get('customer_signature')
        executor_signature = request.form.get('executor_signature')
        state_service_signature = request.form.get('state_service_signature')
        subcontractor_signature = request.form.get('subcontractor_signature')

        article = Article(
            customer=customer,
            executor=executor,
            object_name=object_name,
            montaj=montaj,
            object=object,
            system=system,
            company=company,
            plan=plan,
            completed_work=completed_work,
            materials=materials,
            hours=hours,
            start_time=start_time,
            end_time=end_time,
            date=date,

            # 🔒 НОМЕР АКТА — ТОЛЬКО С СЕРВЕРА
            act_number=next_act_number,

            executor_name=executor_name,
            customer_signature=customer_signature,
            executor_signature=executor_signature,
            state_service_signature=state_service_signature,
            subcontractor_signature=subcontractor_signature
        )

        maintenance_log = MaintenanceLog(
            article=article,
            customer=customer,
            executor=executor,
            object_name=object_name,
            system=system,
            jurnalobs=jurnalobs,
            task_type="Обслуживание",
            work_name=completed_work,
            materials_used=materials,
            start_date=start_time.date(),
            end_date=end_time.date(),
            status="Выполнено",
            comments="Завершено успешно"
        )

        try:
            db.session.add(article)
            db.session.add(maintenance_log)
            db.session.commit()
            flash("Запись акта и журнала успешно добавлены!", "success")
            return redirect(url_for('posts'))
        except Exception as e:
            db.session.rollback()
            flash(f"Ошибка при добавлении: {e}", "danger")

    # ---------- GET (ОТКРЫТИЕ СТРАНИЦЫ) ----------
    system = request.args.get('system')

    system_executor_map = {
        'VISY (АСКУТП) ГРНЗ': 'ТОО «IT Avenues»',
        'VISY(Весогабарит)': 'ТОО «IT Avenues»',
        'АСРК': 'ТОО «IT Avenues»',
        'ИБП': 'ТОО «IT Avenues»',
        'ИДК': 'ТОО «IT Avenues»',
        'Кондиционирование': 'ТОО «IT Avenues»',
        'Орг. техника': 'ТОО «IT Avenues»',
        'Серверное оборудование': 'ТОО «IT Avenues»',
        'СИК': 'ТОО «IT Avenues»',
        'СКС': 'ТОО «IT Avenues»',
        'АСКДТС СКУД': 'ТОО «GPS TRANS ASIA»',
        'АСО': 'ТОО «GPS TRANS ASIA»',
        'Видеонаблюдение': 'ТОО «GPS TRANS ASIA»',
        'Дезинфекция Вирстон': 'ТОО «GPS TRANS ASIA»',
        'Дисплеи NEC': 'ТОО «GPS TRANS ASIA»',
        'ПС': 'ТОО «GPS TRANS ASIA»',
        'СДД': 'ТОО «GPS TRANS ASIA»',
        'Тепловизоры': 'ТОО «GPS TRANS ASIA»'
    }

    if system:
        executor = system_executor_map.get(system, '')
        system_readonly = True
    else:
        executor = ''
        system_readonly = False

    return render_template(
        "create.html",
        system=system,
        executor=executor,
        system_readonly=system_readonly,
        next_act_number=next_act_number   # 👈 ВАЖНО
    )





@app.route('/create_journal', methods=['GET', 'POST'])
def create_journal():
    return render_template('create_journal.html')



@app.route('/articles/<int:article_id>/edit', methods=['GET', 'POST'])
def edit_article(article_id):
    article = Article.query.get_or_404(article_id)

    if request.method == 'POST':
        article.customer = request.form['customer']
        article.executor = request.form['executor']
        article.object_name = request.form['object_name']
        article.system = request.form['system']
        article.object = request.form['object']
        article.plan = request.form['plan']
        article.completed_work = request.form['completed_work']
        article.materials = request.form['materials']
        article.executor_name = request.form['executor_name']
        article.hours = int(request.form['hours'])

        # 🔥 ПАРСИМ ДАТУ
        article.date = datetime.strptime(
            request.form['date'], '%Y-%m-%d'
        ).date()

        # 🔥 ПАРСИМ ВРЕМЯ
        article.start_time = datetime.strptime(
            request.form['start_time'], '%Y-%m-%dT%H:%M'
        )

        article.end_time = datetime.strptime(
            request.form['end_time'], '%Y-%m-%dT%H:%M'
        )

        article.customer_signature = request.form['customer_signature']
        article.executor_signature = request.form['executor_signature']
        article.subcontractor_signature = request.form.get('subcontractor_signature')
        article.state_service_signature = request.form['state_service_signature']

        db.session.commit()
        return redirect(url_for('posts_detail', id=article.id))



    return render_template('edit.html', article=article)



###if __name__ == "__main__":
## app.run(debug=True)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


