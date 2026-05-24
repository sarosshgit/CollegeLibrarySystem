from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

    # Relationship with IssueRecord
    issue_records = db.relationship('IssueRecord', backref='student', lazy=True)

    def __repr__(self):
        return f'<Student {self.name}>'

class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    available = db.Column(db.Boolean, default=True)

    # Relationship with IssueRecord
    issue_records = db.relationship('IssueRecord', backref='book', lazy=True)

    def __repr__(self):
        return f'<Book {self.title}>'

class IssueRecord(db.Model):
    __tablename__ = 'issue_records'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    issue_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    return_date = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<IssueRecord {self.id}>'
