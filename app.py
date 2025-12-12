from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_admin import Admin, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from wtforms import StringField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email
from werkzeug.utils import secure_filename
from markupsafe import Markup
import os

# -------------------------------------------------
# Flask App & Config
# -------------------------------------------------
app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///techchampp.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# -------------------------------------------------
# Models
# -------------------------------------------------
class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    sector = db.Column(db.String(50), nullable=False)
    domain = db.Column(db.String(100), nullable=False)
    qualification = db.Column(db.String(100), nullable=False)
    resume = db.Column(db.String(200))

class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    course = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(20), nullable=False)

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)

with app.app_context():
    db.create_all()

# -------------------------------------------------
# Dynamic Domain Choices
# -------------------------------------------------
domain_choices = {
    'IT': [
        ('Full Stack Developer', 'Full Stack Developer'),
        ('Python Developer', 'Python Developer'),
        ('Java Developer', 'Java Developer'),
        ('Data Analyst', 'Data Analyst'),
        ('DevOps Engineer', 'DevOps Engineer')
    ],
    'Non-IT': [
        ('BPO Executive', 'BPO Executive'),
        ('Customer Support', 'Customer Support'),
        ('Sales Executive', 'Sales Executive'),
        ('HR Assistant', 'HR Assistant')
    ],
    'Banking': [
        ('Banking Operations', 'Banking Operations'),
        ('KYC Analyst', 'KYC Analyst'),
        ('Loan Processor', 'Loan Processor')
    ],
    'Abroad Jobs': [
        ('Software Engineer (USA)', 'Software Engineer (USA)'),
        ('QA Tester (Canada)', 'QA Tester (Canada)'),
        ('Cloud Engineer (UK)', 'Cloud Engineer (UK)')
    ],
    'Abroad Studies': [
        ('MS in CS (USA)', 'MS in CS (USA)'),
        ('MBA (Canada)', 'MBA (Canada)'),
        ('Data Science (Germany)', 'Data Science (Germany)')
    ]
}

# -------------------------------------------------
# Forms
# -------------------------------------------------
class ApplicationForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[DataRequired()])
    sector = StringField('Sector', validators=[DataRequired()])
    domain = SelectField('Domain', validators=[DataRequired()])
    qualification = StringField('Qualification', validators=[DataRequired()])
    resume = FileField('Resume', validators=[FileRequired()])

class EnrollmentForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[DataRequired()])
    course = StringField('Course', validators=[DataRequired()])
    duration = SelectField('Duration', choices=[
        ('3','3 Months'),('6','6 Months'),('9','9 Months'),('12','12 Months')
    ], validators=[DataRequired()])

class ContactForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired()])   # ADD THIS
    message = TextAreaField('Message', validators=[DataRequired()])


# -------------------------------------------------
# Custom Admin Views
# -------------------------------------------------
class ApplicationModelView(ModelView):
    column_list = ['id', 'name', 'email', 'phone', 'sector', 'domain', 'qualification', 'resume']
    column_labels = {'resume': 'Resume'}
    column_formatters = {
        'resume': lambda v, c, m, p: m.resume and Markup(
            f'<a href="/download_resume/{m.resume}" target="_blank">Download {m.resume}</a>'
        ) or 'No file'
    }

class EnrollmentModelView(ModelView):
    column_list = ['id', 'name', 'email', 'phone', 'course', 'duration']
    column_labels = {
        'name': 'Name',
        'email': 'Email',
        'phone': 'Phone',
        'course': 'Course',
        'duration': 'Duration (Months)'
    }

class ContactModelView(ModelView):
    column_list = ['id', 'name', 'email', 'message']
    column_labels = {
        'name': 'Name',
        'email': 'Email',
        'subject':'Subject',
        'message': 'Message'
    }

# -------------------------------------------------
# Admin Panel (Secure)
# -------------------------------------------------
class SecureAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return session.get('logged_in')
    def inaccessible_callback(self, name, **kwargs):
        flash('Please log in to access admin.', 'warning')
        return redirect(url_for('login'))

admin = Admin(app, name='TechChampp Admin', index_view=SecureAdminIndexView())
admin.add_view(ApplicationModelView(Application, db.session, name='Applications'))
admin.add_view(EnrollmentModelView(Enrollment, db.session, name='Enrollments'))
admin.add_view(ContactModelView(Contact, db.session, name='Contacts'))

# -------------------------------------------------
# Routes
# -------------------------------------------------
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/career')
def career():
    return render_template('career.html')

@app.route('/train')
def train():
    # Create form instance for the training page
    form = EnrollmentForm()
    return render_template('train.html', form=form)

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/about')
def about():
    return render_template('about.html')

# -------------------------------------------------
# Career Apply Page
# -------------------------------------------------
@app.route('/career/apply')
def apply_page():
    sector = request.args.get('sector')
    if not sector or sector not in domain_choices:
        flash('Invalid sector selected.', 'danger')
        return redirect(url_for('career'))

    form = ApplicationForm()
    form.sector.data = sector
    form.domain.choices = domain_choices[sector]
    return render_template('apply_form.html', form=form, sector=sector)

# -------------------------------------------------
# Submit Application
# -------------------------------------------------
@app.route('/apply', methods=['POST'])
def apply():
    sector = request.form.get('sector')
    if not sector or sector not in domain_choices:
        flash('Invalid sector.', 'danger')
        return redirect(url_for('career'))

    form = ApplicationForm()
    form.sector.data = sector
    form.domain.choices = domain_choices[sector]

    if form.validate_on_submit():
        filename = secure_filename(form.resume.data.filename)
        form.resume.data.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        entry = Application(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            sector=sector,
            domain=form.domain.data,
            qualification=form.qualification.data,
            resume=filename
        )
        db.session.add(entry)
        db.session.commit()
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('career'))
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{getattr(form, field).label.text}: {error}", 'danger')
        return redirect(url_for('apply_page', sector=sector))

# -------------------------------------------------
# Download Resume
# -------------------------------------------------
@app.route('/download_resume/<filename>')
def download_resume(filename):
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
    except FileNotFoundError:
        flash('Resume not found.', 'danger')
        return redirect(url_for('admin.index'))

# -------------------------------------------------
# Training Enroll - UPDATED VERSION
# -------------------------------------------------
@app.route('/enroll', methods=['POST'])
def enroll():
    try:
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        course = request.form.get('course')
        duration = request.form.get('duration')
        
        # Basic validation
        if not all([name, email, phone, course, duration]):
            flash('All fields are required!', 'danger')
            return redirect(url_for('train'))
        
        # Save to database
        entry = Enrollment(
            name=name,
            email=email,
            phone=phone,
            course=course,
            duration=duration
        )
        
        db.session.add(entry)
        db.session.commit()
        
        flash('🎉 Enrollment successful! We will contact you within 24 hours.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('❌ Error saving enrollment. Please try again.', 'danger')
        print(f"Enrollment error: {e}")
    
    return redirect(url_for('train'))

# -------------------------------------------------
# Contact → WhatsApp Redirect
# -------------------------------------------------
@app.route("/contact_submit", methods=["POST"])
def contact_submit():
    name = request.form.get('name')
    email = request.form.get('email')
    subject = request.form.get('subject')
    message = request.form.get('message')

    if not name or not email or not subject or not message:
        flash("Please fill all fields.", "danger")
        return redirect(url_for('contact'))

    entry = Contact(name=name, email=email, subject=subject, message=message)
    db.session.add(entry)
    db.session.commit()

    text = f"Name: {name}%0AEmail: {email}%0ASubject: {subject}%0AMessage: {message}"
    whatsapp_url = f"https://wa.me/919876543210?text={text}"

    flash("Message saved! Redirecting to WhatsApp...", "success")
    return redirect(whatsapp_url)

        

# -------------------------------------------------
# Admin Login
# -------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('username') == 'admin' and request.form.get('password') == 'admin':
            session['logged_in'] = True
            flash('Logged in successfully!', 'success')
            return redirect(url_for('admin.index'))
        flash('Invalid credentials.', 'danger')
    return '''
    <form method="post" style="max-width:320px;margin:100px auto;padding:30px;background:#1e293b;border-radius:12px;color:#fff;">
        <h3 style="text-align:center;margin-bottom:20px;">Admin Login</h3>
        <input type="text" name="username" placeholder="Username" required style="width:100%;padding:12px;margin:8px 0;border-radius:8px;border:1px solid #334155;background:#334155;color:#fff;">
        <input type="password" name="password" placeholder="Password" required style="width:100%;padding:12px;margin:8px 0;border-radius:8px;border:1px solid #334155;background:#334155;color:#fff;">
        <button type="submit" style="width:100%;padding:12px;background:#0ea5e9;color:#fff;border:none;border-radius:8px;font-weight:600;margin-top:10px;">Login</button>
    </form>
    '''

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('Logged out.', 'info')
    return redirect(url_for('login'))

# -------------------------------------------------
# Run App
# -------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True) 