from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, Response
from models import db, Student, Book, IssueRecord
from config import Config
from datetime import datetime
from io import BytesIO, StringIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import csv

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Create tables before first request
with app.app_context():
    db.create_all()

    # Add default admin and sample data if database is empty
    if Student.query.count() == 0:
        # Add sample students
        student1 = Student(name="John Doe", email="john@student.com", password="password123")
        student2 = Student(name="Jane Smith", email="jane@student.com", password="password123")
        db.session.add(student1)
        db.session.add(student2)
        db.session.commit()

    if Book.query.count() == 0:
        # Add sample books
        books = [
            Book(title="Introduction to Computer Science", author="Thomas H. Cormen", available=True),
            Book(title="Data Structures and Algorithms", author="Robert Sedgewick", available=True),
            Book(title="Web Development with Flask", author="Miguel Grinberg", available=True),
            Book(title="Database Systems Concepts", author="Abraham Silberschatz", available=True),
            Book(title="Operating System Concepts", author="Peter Galvin", available=True),
            
        ]
        for book in books:
            db.session.add(book)
        db.session.commit()

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    # Check for admin login
    if email == 'admin@library.com' and password == 'admin123':
        session['user_id'] = 0
        session['role'] = 'admin'
        session['name'] = 'Admin'
        flash('Welcome Admin!', 'success')
        return redirect(url_for('dashboard'))

    # Check for student login
    student = Student.query.filter_by(email=email, password=password).first()
    if student:
        session['user_id'] = student.id
        session['role'] = 'student'
        session['name'] = student.name
        flash(f'Welcome {student.name}!', 'success')
        return redirect(url_for('dashboard'))

    flash('Invalid credentials!', 'error')
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        # Check if email already exists
        if Student.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register'))

        student = Student(name=name, email=email, password=password)
        db.session.add(student)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('index'))

    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('index'))

    if session.get('role') == 'admin':
        total_books = Book.query.count()
        available_books = Book.query.filter_by(available=True).count()
        issued_books = total_books - available_books
        total_students = Student.query.count()

        return render_template('dashboard.html', 
                             total_books=total_books,
                             available_books=available_books,
                             issued_books=issued_books,
                             total_students=total_students,
                             role='admin')
    else:
        student_id = session['user_id']
        issued_records = IssueRecord.query.filter_by(student_id=student_id, return_date=None).all()
        total_books = Book.query.count()
        available_books = Book.query.filter_by(available=True).count()
        issued_books = total_books - available_books

        return render_template('dashboard.html',
                             issued_records=issued_records,
                             total_books=total_books,
                             available_books=available_books,
                             issued_books=issued_books,
                             role='student')

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Admin access required', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')

        book = Book(title=title, author=author, available=True)
        db.session.add(book)
        db.session.commit()

        flash('Book added successfully!', 'success')
        return redirect(url_for('view_books'))

    return render_template('add_book.html')

@app.route('/view_books')
def view_books():
    if 'user_id' not in session:
        flash('Please login first', 'error')
        return redirect(url_for('index'))

    search_query = request.args.get('search', '')
    if search_query:
        books = Book.query.filter(
            (Book.title.contains(search_query)) | 
            (Book.author.contains(search_query))
        ).all()
    else:
        books = Book.query.all()

    return render_template('view_books.html', books=books)

@app.route('/issue_book', methods=['GET', 'POST'])
def issue_book():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Admin access required', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'issue':
            student_id = request.form.get('student_id')
            book_id = request.form.get('book_id')

            book = Book.query.get(book_id)
            if not book.available:
                flash('Book is not available!', 'error')
                return redirect(url_for('issue_book'))

            issue_record = IssueRecord(
                student_id=student_id,
                book_id=book_id,
                issue_date=datetime.now()
            )
            book.available = False

            db.session.add(issue_record)
            db.session.commit()

            flash('Book issued successfully!', 'success')

        elif action == 'return':
            record_id = request.form.get('record_id')
            record = IssueRecord.query.get(record_id)

            if record:
                record.return_date = datetime.now()
                book = Book.query.get(record.book_id)
                book.available = True
                db.session.commit()
                flash('Book returned successfully!', 'success')

    students = Student.query.all()
    available_books = Book.query.filter_by(available=True).all()
    issued_records = IssueRecord.query.filter_by(return_date=None).all()

    return render_template('issue_book.html', 
                         students=students, 
                         available_books=available_books,
                         issued_records=issued_records)

# STUDENT REPORTS ROUTES
@app.route('/my_reports')
def my_reports():
    if 'user_id' not in session or session.get('role') != 'student':
        flash('Please login as student', 'error')
        return redirect(url_for('index'))
    return render_template('reports.html')

@app.route('/download_my_books_pdf')
def download_my_books_pdf():
    if 'user_id' not in session or session.get('role') != 'student':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    student_id = session['user_id']
    student = Student.query.get(student_id)
    issued_books = IssueRecord.query.filter_by(student_id=student_id).all()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Title
    title = Paragraph(f"<b>My Issued Books Report</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Student Info
    info = Paragraph(f"Student: {student.name}<br/>Email: {student.email}<br/>Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal'])
    elements.append(info)
    elements.append(Spacer(1, 12))

    # Table Data
    data = [['Book ID', 'Book Title', 'Author', 'Issue Date', 'Return Date', 'Status']]
    for record in issued_books:
        book = Book.query.get(record.book_id)
        status = 'Returned' if record.return_date else 'Issued'
        data.append([
            str(book.id),
            book.title,
            book.author,
            record.issue_date.strftime('%Y-%m-%d'),
            record.return_date.strftime('%Y-%m-%d') if record.return_date else 'N/A',
            status
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f'my_books_{datetime.now().strftime("%Y%m%d")}.pdf', mimetype='application/pdf')

@app.route('/download_my_books_csv')
def download_my_books_csv():
    if 'user_id' not in session or session.get('role') != 'student':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    student_id = session['user_id']
    issued_books = IssueRecord.query.filter_by(student_id=student_id).all()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Book ID', 'Book Title', 'Author', 'Issue Date', 'Return Date', 'Status'])

    for record in issued_books:
        book = Book.query.get(record.book_id)
        status = 'Returned' if record.return_date else 'Issued'
        writer.writerow([
            book.id,
            book.title,
            book.author,
            record.issue_date.strftime('%Y-%m-%d'),
            record.return_date.strftime('%Y-%m-%d') if record.return_date else 'N/A',
            status
        ])

    output.seek(0)
    return Response(output, mimetype='text/csv', headers={'Content-Disposition': f'attachment; filename=my_books_{datetime.now().strftime("%Y%m%d")}.csv'})

# ADMIN REPORTS ROUTES
@app.route('/admin_reports')
def admin_reports():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Admin access required', 'error')
        return redirect(url_for('index'))
    return render_template('admin_reports.html')

@app.route('/download_all_books_pdf')
def download_all_books_pdf():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    books = Book.query.all()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    title = Paragraph("<b>All Books Report</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    info = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>Total Books: {len(books)}", styles['Normal'])
    elements.append(info)
    elements.append(Spacer(1, 12))

    data = [['ID', 'Title', 'Author', 'Status']]
    for book in books:
        status = 'Available' if book.available else 'Issued'
        data.append([str(book.id), book.title, book.author, status])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f'all_books_{datetime.now().strftime("%Y%m%d")}.pdf', mimetype='application/pdf')

@app.route('/download_all_students_pdf')
def download_all_students_pdf():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    students = Student.query.all()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    title = Paragraph("<b>All Students Report</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    info = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>Total Students: {len(students)}", styles['Normal'])
    elements.append(info)
    elements.append(Spacer(1, 12))

    data = [['ID', 'Name', 'Email', 'Books Issued']]
    for student in students:
        issued_count = IssueRecord.query.filter_by(student_id=student.id, return_date=None).count()
        data.append([str(student.id), student.name, student.email, str(issued_count)])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f'all_students_{datetime.now().strftime("%Y%m%d")}.pdf', mimetype='application/pdf')

@app.route('/download_issue_history_pdf')
def download_issue_history_pdf():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    records = IssueRecord.query.order_by(IssueRecord.issue_date.desc()).all()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    title = Paragraph("<b>Book Issue History Report</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    info = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}<br/>Total Records: {len(records)}", styles['Normal'])
    elements.append(info)
    elements.append(Spacer(1, 12))

    data = [['Student', 'Book', 'Issue Date', 'Return Date', 'Status']]
    for record in records:
        student = Student.query.get(record.student_id)
        book = Book.query.get(record.book_id)
        status = 'Returned' if record.return_date else 'Active'
        data.append([
            student.name,
            book.title,
            record.issue_date.strftime('%Y-%m-%d'),
            record.return_date.strftime('%Y-%m-%d') if record.return_date else 'N/A',
            status
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f'issue_history_{datetime.now().strftime("%Y%m%d")}.pdf', mimetype='application/pdf')

@app.route('/download_all_books_csv')
def download_all_books_csv():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    books = Book.query.all()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Title', 'Author', 'Status'])

    for book in books:
        status = 'Available' if book.available else 'Issued'
        writer.writerow([book.id, book.title, book.author, status])

    output.seek(0)
    return Response(output, mimetype='text/csv', headers={'Content-Disposition': f'attachment; filename=all_books_{datetime.now().strftime("%Y%m%d")}.csv'})

@app.route('/download_all_students_csv')
def download_all_students_csv():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))

    students = Student.query.all()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Name', 'Email', 'Books Currently Issued'])

    for student in students:
        issued_count = IssueRecord.query.filter_by(student_id=student.id, return_date=None).count()
        writer.writerow([student.id, student.name, student.email, issued_count])

    output.seek(0)
    return Response(output, mimetype='text/csv', headers={'Content-Disposition': f'attachment; filename=all_students_{datetime.now().strftime("%Y%m%d")}.csv'})

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
