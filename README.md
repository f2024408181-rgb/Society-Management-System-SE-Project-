# Society Membership Management System

A comprehensive Flask-based web application for managing society memberships with full CRUD operations, advanced search, and sorting capabilities.

## 🔐 Login Credentials
- **Username:** `admin`
- **Password:** `admin123`

## 🚀 Features

### Core Features
1. **Authentication System**
   - Secure login/logout functionality
   - Session management
   - Access control

2. **Member Management (CRUD)**
   - ✅ **Add Members** - Add new society members with complete information
   - 🔍 **Search Members** - Find by Student ID or Society
   - ✏️ **Update Members** - Edit existing member information
   - 🗑️ **Delete Members** - Remove members with confirmation dialog

3. **Advanced Search & Sorting** ⭐ NEW
   - Search by Student ID
   - Search by Society Name
   - **Sort Results by:**
     - Gender (alphabetically)
     - Position (A-Z ascending)
     - Position (Z-A descending)
     - Name (A-Z) - Bonus feature
   - Sorting applied only to displayed results (client-side, no database changes)

4. **Professional UI/UX**
   - Modern gradient design
   - Responsive layout (mobile-friendly)
   - Smooth animations and transitions
   - Clean table with hover effects
   - Color-coded messages (success/error)
   - Intuitive collapsible forms

### Supported Societies
- UMT IEEE
- UMT ACM
- UMT CSS
- UMT IEEE-WIE
- UMT Robotics
- UMT Cybersecurity

### Available Positions
- Volunteer
- President
- Vice President
- Vice President Female
- Treasurer
- General Secretary
- Media Secretary

## 📋 Prerequisites

- Docker & Docker Compose
- Python 3.9+ (if running without Docker)

## 🐳 Running with Docker (Recommended)

### Initial Setup
```bash
# Build the Docker image
docker-compose build

# Start the application
docker-compose up
```

### Access the Application
Open your browser and navigate to:
```
http://localhost:5000
```

### Stop the Application
```bash
# Stop containers
docker-compose down

# Stop and remove volumes (reset database)
docker-compose down -v
```

## 🧪 Running Tests

### Run All Tests
```bash
# Inside Docker container
docker-compose run web pytest tests/ -v

# Or, run with more detailed output
docker-compose run web pytest tests/ -v -s
```

### Run Specific Test Files
```bash
# Test authentication only
docker-compose run web pytest tests/test_auth.py -v

# Test member operations only
docker-compose run web pytest tests/test_members.py -v
```

### Run Specific Test Cases
```bash
# Test only sorting functionality
docker-compose run web pytest tests/test_members.py::test_sort_by_gender_positive -v

# Test only CRUD operations
docker-compose run web pytest tests/test_members.py::test_full_crud_workflow_integration -v
```

### Test Coverage Report
```bash
# Install coverage tool
docker-compose run web pip install pytest-cov --break-system-packages

# Run tests with coverage
docker-compose run web pytest tests/ --cov=app --cov-report=html

# Coverage report will be in htmlcov/index.html
```

## 📊 Test Suite Overview

### Test Statistics
- **Total Tests:** 47+ comprehensive test cases
- **Coverage Areas:** 10 major feature categories

### Test Categories

#### 1. Authentication Tests (5 tests)
- ✅ Positive: Valid login
- ❌ Negative: Invalid credentials
- 🔒 Access control without login
- 🚪 Logout functionality
- 📄 Login page loading

#### 2. Add Member Tests (6 tests)
- ✅ Positive: Successful member addition
- ❌ Negative: Duplicate student ID rejection
- 📋 All positions acceptance
- 🏢 All societies acceptance
- 👥 Different genders support

#### 3. Search/Find Tests (5 tests)
- ✅ Positive: Find by Student ID
- ✅ Positive: Find by Society
- ❌ Negative: Non-existent student
- ❌ Negative: Empty society results
- 📊 Position display in results

#### 4. Update Member Tests (5 tests)
- ✅ Positive: Successful update
- ❌ Negative: Update non-existent member
- 📝 All fields updatable
- 🔐 Student ID preservation
- ✔️ Data integrity after update

#### 5. Delete Member Tests (5 tests)
- ✅ Positive: Successful deletion
- ❌ Negative: Delete non-existent member
- 🔄 Re-add after deletion
- 👥 Multiple members deletion safety
- ✔️ Deletion verification

#### 6. Sorting Tests (8 tests) ⭐ NEW FEATURE
- ✅ Positive: Sort by gender
- ✅ Positive: Sort by position (ascending)
- ✅ Positive: Sort by position (descending)
- 🎯 Edge case: Empty result set
- 🎯 Edge case: Single member
- 🎯 Edge case: Sort controls visibility
- 🎁 Bonus: Sort by name

#### 7. UI/Form Tests (3 tests)
- 📋 Collapsible forms existence
- ✏️ Edit form appearance
- ❌ Edit form error handling

#### 8. Data Integrity Tests (2 tests)
- 🔐 Student ID uniqueness
- ✔️ Field preservation

#### 9. Edge Case Tests (6 tests)
- 🔤 Special characters in names
- 📏 Long student IDs
- 🔍 Search case sensitivity
- 👥 Multiple members same name
- 📊 Results count accuracy

#### 10. Integration Tests (2 tests)
- 🔄 Full CRUD workflow
- 🏢 Society filtering accuracy

### Test Naming Convention
- `test_*_positive` - Tests expected successful behavior
- `test_*_negative` - Tests error handling and validation
- `test_*_edge_case` - Tests boundary conditions
- `test_*_integration` - Tests complete workflows

## 🗂️ Project Structure

```
society-membership-system/
├── app/
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── auth_controller.py      # Authentication logic
│   │   └── member_controller.py    # Member CRUD operations
│   ├── models/
│   │   ├── __init__.py
│   │   ├── db_init.py             # Database initialization
│   │   └── member_model.py        # Database operations
│   ├── static/
│   │   └── style.css              # Professional CSS styling
│   ├── views/
│   │   ├── __init__.py
│   │   ├── home.html              # Main dashboard
│   │   └── login.html             # Login page
│   ├── __init__.py
│   └── app.py                     # Flask application setup
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # Pytest configuration
│   ├── test_auth.py               # Authentication tests
│   └── test_members.py            # Member operation tests (47+ tests)
├── db/
│   └── members.db                 # SQLite database (auto-created)
├── docker-compose.yml             # Docker composition
├── Dockerfile                     # Docker image definition
├── requirements.txt               # Python dependencies
├── run.py                         # Application entry point
└── README.md                      # This file
```

## 🛠️ Development

### Running Without Docker
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python run.py

# Run tests
pytest tests/ -v
```

### Adding New Features

When adding new features, remember to:
1. ✅ Implement the feature in appropriate controller/model
2. ✅ Update the HTML templates if needed
3. ✅ Write at least one positive test case
4. ✅ Write at least one negative test case
5. ✅ Consider edge cases
6. ✅ Update this README

### Test-Driven Development (TDD)
```bash
# 1. Write your test first
# 2. Run tests - they should fail
pytest tests/test_members.py::test_your_new_feature -v

# 3. Implement the feature
# 4. Run tests - they should pass
pytest tests/test_members.py::test_your_new_feature -v
```

## 📝 Database Schema

```sql
CREATE TABLE members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    gender TEXT NOT NULL,
    student_id TEXT NOT NULL UNIQUE,
    society_name TEXT NOT NULL,
    date_joined TEXT NOT NULL,
    position TEXT NOT NULL
);
```

## 🎨 UI Features

- **Gradient Backgrounds:** Modern purple gradient theme
- **Responsive Design:** Works on desktop, tablet, and mobile
- **Interactive Tables:** Hover effects and action buttons
- **Smart Forms:** Auto-validation and error messages
- **Smooth Animations:** Fade-in effects for better UX
- **Color-Coded Messages:** Green for success, red for errors
- **Professional Typography:** System fonts for clean look

## 🔧 Configuration

### Environment Variables
- `FLASK_ENV` - Set to `development` for debug mode (default in docker-compose)

### Ports
- Application runs on port `5000`
- Accessible at `http://localhost:5000`

## 🐛 Troubleshooting

### Database Issues
```bash
# Reset database
docker-compose down -v
docker-compose up --build
```

### Port Already in Use
```bash
# Change port in docker-compose.yml
ports:
  - "5001:5000"  # Use 5001 instead
```

### Tests Failing
```bash
# Ensure you're in the right directory
cd /path/to/project

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up

# Run tests again
docker-compose run web pytest tests/ -v
```

## 📚 Additional Resources

### Flask Documentation
- [Flask Official Docs](https://flask.palletsprojects.com/)
- [Jinja2 Templates](https://jinja.palletsprojects.com/)

### Testing Documentation
- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)

### Docker Documentation
- [Docker Compose](https://docs.docker.com/compose/)
- [Dockerfile Reference](https://docs.docker.com/engine/reference/builder/)

## 👥 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Write tests for your feature
4. Implement your feature
5. Ensure all tests pass (`pytest tests/ -v`)
6. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
7. Push to the branch (`git push origin feature/AmazingFeature`)
8. Open a Pull Request

## 📄 License

This project is created for educational purposes.

## ✅ Checklist for Submission

Before submitting, ensure:
- [ ] All tests pass (`pytest tests/ -v`)
- [ ] Application runs without errors (`docker-compose up`)
- [ ] Database is initialized properly
- [ ] Login works with provided credentials
- [ ] All CRUD operations function correctly
- [ ] Sorting feature works for gender and position
- [ ] UI is professional and responsive
- [ ] Code is clean and well-commented
- [ ] README is up to date

## 🎓 Student Tasks Completed

- ✅ **Add validation** - Form validation implemented
- ✅ **Update / delete members** - Full CRUD operations
- ✅ **Improve UI** - Professional CSS with modern design
- ✅ **Add roles** - All 7 positions supported
- ✅ **Add reports** - Search and sort functionality
- ✅ **Sorting feature** - By gender and position (ascending/descending)
- ✅ **Automated tests** - 47+ comprehensive test cases

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review test cases for examples
3. Consult Flask/Pytest documentation
4. Check application logs: `docker-compose logs -f`

---

**Happy Coding! 🚀**
