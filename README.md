# College Library Management System

A comprehensive Flask-based web application for managing college library operations with report generation capabilities.

## Features

### For Students:
- User registration and login
- View available books with search functionality
- Track personally issued books
- Generate and download reports (PDF/CSV) of issued books

### For Admin:
- Secure admin login (admin@library.com / admin123)
- Add new books to library
- Issue books to students
- Accept book returns
- View comprehensive library statistics
- Generate multiple reports:
  - All Books Report (PDF/CSV)
  - All Students Report (PDF/CSV)
  - Issue History Report (PDF)

## Installation

1. Install Python 3.8 or higher

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open browser and navigate to:
```
http://127.0.0.1:5000
```

## Default Credentials

**Admin Login:**
- Email: admin@library.com
- Password: admin123

**Sample Student Login:**
- Email: john@student.com
- Password: password123

## Project Structure

```
college_library_system/
│
├── app.py                      # Main Flask application
├── models.py                   # Database models
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   └── js/
│       └── script.js          # Client-side JavaScript
│
└── templates/
    ├── index.html             # Login page
    ├── register.html          # Registration page
    ├── dashboard.html         # Dashboard (student/admin)
    ├── add_book.html          # Add book form (admin)
    ├── view_books.html        # View all books
    ├── issue_book.html        # Issue/return books (admin)
    ├── reports.html           # Student reports page
    └── admin_reports.html     # Admin reports page
```

## Database

The application uses SQLite database (`library.db`) with three tables:
- **students**: Student information
- **books**: Book inventory
- **issue_records**: Book issue/return history

Database is automatically created on first run with sample data.

## Report Generation

### Student Reports:
- My Issued Books Report (PDF/CSV)

### Admin Reports:
- All Books Report (PDF/CSV)
- All Students Report (PDF/CSV)
- Issue History Report (PDF)

All reports include timestamps and are professionally formatted.

## Technologies Used

- **Backend**: Flask, SQLAlchemy
- **Frontend**: HTML5, CSS3, JavaScript
- **Database**: SQLite
- **Report Generation**: ReportLab (PDF), CSV
- **Session Management**: Flask Sessions

## Security Features

- Session-based authentication
- Role-based access control (Student/Admin)
- Input validation
- Password protection
- Route protection

## Usage

1. **Register as Student**: Create new account with name, email, and password
2. **Login**: Use credentials to access dashboard
3. **Browse Books**: Search and view available books
4. **Issue Books** (Admin): Select student and book to issue
5. **Return Books** (Admin): Process book returns
6. **Generate Reports**: Download reports in PDF or CSV format

## Notes

- Admin account is hardcoded for security
- Students can only view their own issued books
- Admin can manage all library operations
- All reports are timestamped and downloadable
- Search functionality available for books

## Future Enhancements

- Email notifications for due dates
- Fine calculation for overdue books
- Book reservation system
- Multi-admin support
- Advanced search and filters
- Book categories and ratings

## License

This project is open source and available for educational purposes.
