# Communication_LTD - Cybersecurity Project

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.1.2-green.svg)
![Security](https://img.shields.io/badge/security-enhanced-brightgreen.svg)
![Project](https://img.shields.io/badge/project-cybersecurity-red.svg)
![Status](https://img.shields.io/badge/status-educational-yellow.svg)

A comprehensive cybersecurity project implementing secure web development principles for an internet service provider management system. This project demonstrates both secure coding practices and common web vulnerabilities for educational purposes.

## 🚀 Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd cybersecurity-project

# Set up virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure the application
cp config/.env.example config/.env
# Edit config/.env with your settings

# Run the application
python Server/main.py
```

Access the application at `http://localhost:5000`

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Architecture](#architecture)
- [Security Implementation](#security-implementation)
- [Installation Guide](#installation-guide)
- [Configuration](#configuration)
- [API Documentation](#api-documentation)
- [Security Testing](#security-testing)
- [Project Requirements](#project-requirements)
- [License](#license)

## 🎯 Project Overview

This project was developed as a comprehensive cybersecurity final project, implementing secure web development principles for Communication_LTD, a fictional internet service provider. The system demonstrates:

- **Secure Development Practices**: Implementation of industry-standard security measures
- **Vulnerability Demonstration**: Educational examples of common web vulnerabilities
- **Defense Mechanisms**: Protection against XSS, SQL Injection, and authentication attacks

## ⭐ Features

### 🔐 Authentication & Security
- **User Registration** with complex password requirements
- **Secure Password Storage** using PBKDF2-HMAC + Salt
- **Multi-factor Authentication** support
- **Password Reset Flow** with SHA-1 verification codes
- **Session Management** with secure tokens
- **Brute Force Protection** with configurable attempt limits

### 👥 User Management
- **User Registration** with email validation
- **Password Change** functionality with current password verification
- **Account Recovery** through secure email verification
- **User Profile** management

### 🏢 Customer Management
- **Add New Customers** with validated information
- **Customer Data Display** with secure rendering
- **Data Validation** and sanitization
- **Customer Database** management

### 🛡️ Security Features
- **XSS Protection** through input sanitization and output encoding
- **SQL Injection Prevention** using parameterized queries
- **CSRF Protection** with secure tokens
- **Input Validation** at multiple layers
- **Secure Headers** implementation

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│                 │    │                 │    │                 │
│  Client Layer   │◄──►│  Server Layer   │◄──►│  Database Layer │
│   (Templates)   │    │    (Flask)      │    │     (SQLite)    │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        ▲                        ▲                        ▲
        │                        │                        │
        │                        │                        │
        │       ┌─────────────────┐                       │
        └──────►│  Static Assets  │                       │
                │   (CSS/JS)      │                       │
                └─────────────────┘                       │
                                          ┌─────────────────┐
                                          │  Configuration  │◄─┘
                                          │     Files       │
                                          └─────────────────┘
```

### Project Structure
```
cybersecurity-project/
├── Client/                 # Frontend components
│   ├── services/          # Client-side services
│   ├── static/            # CSS, JS, images
│   └── templates/         # HTML templates
├── Server/                # Backend application
│   ├── core/              # Core functionality
│   ├── db/                # Database models and utilities
│   │   └── models/        # Data models
│   └── routers/           # API route handlers
├── config/                # Configuration files
└── requirements.txt       # Python dependencies
```

## 🔒 Security Implementation

### Password Security
- **PBKDF2-HMAC-SHA256** hashing with configurable iterations
- **Cryptographically secure** random salt generation
- **Password complexity** requirements enforced
- **Password history** tracking to prevent reuse
- **Dictionary attack** prevention

### Authentication Security
- **Secure session management** with timeout
- **Brute force protection** with account lockout
- **Multi-layer validation** for user credentials
- **Secure password reset** with time-limited tokens

### Web Security
- **Input sanitization** to prevent XSS attacks
- **Parameterized queries** to prevent SQL injection
- **CSRF protection** for state-changing operations
- **Secure headers** implementation (CSP, HSTS, etc.)

### Configuration-Based Security
```python
# Security configuration (config file managed)
PASSWORD_MIN_LENGTH = 10
PASSWORD_COMPLEXITY = {
    'uppercase': True,
    'lowercase': True, 
    'digits': True,
    'special_chars': True
}
PASSWORD_HISTORY_COUNT = 3
MAX_LOGIN_ATTEMPTS = 3
DICTIONARY_CHECK_ENABLED = True
```

## 📦 Installation Guide

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Virtual environment support

### Step-by-Step Installation

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd cybersecurity-project
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv .venv
   
   # Activate virtual environment
   # On Windows:
   .venv\Scripts\activate
   
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configuration Setup**
   ```bash
   cp config/.env.example config/.env
   # Edit config/.env with your specific settings
   ```

5. **Database Initialization**
   ```bash
   python Server/db/init_db.py
   ```

6. **Run the Application**
   ```bash
   python Server/main.py
   ```

7. **Access the Application**
   - Open your web browser
   - Navigate to `http://localhost:5000`
   - Register a new account or use default credentials

## ⚙️ Configuration

### Environment Variables
Create a `.env` file in the `config/` directory:

```env
# Application Settings
APP_SECRET_KEY=your_secret_key_here
DEBUG=False
PORT=5000

# Database Configuration
DATABASE_URL=sqlite:///communication_ltd.db

# Security Settings
PASSWORD_MIN_LENGTH=10
MAX_LOGIN_ATTEMPTS=3
SESSION_TIMEOUT=3600

# Email Configuration (for password reset)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### Security Configuration File
The `config/security.json` file controls password policies:

```json
{
  "password": {
    "min_length": 10,
    "require_uppercase": true,
    "require_lowercase": true,
    "require_digits": true,
    "require_special": true,
    "history_count": 3,
    "dictionary_check": true
  },
  "authentication": {
    "max_attempts": 3,
    "lockout_duration": 1800,
    "session_timeout": 3600
  }
}
```

## 📚 API Documentation

### Authentication Endpoints

#### POST /register
Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "string", 
  "password": "string"
}
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "user_id": "integer"
}
```

#### POST /login
Authenticate user credentials.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "token": "jwt_token_string"
}
```

#### POST /forgot-password
Initiate password reset flow.

**Request Body:**
```json
{
  "email": "string"
}
```

#### POST /reset-password
Complete password reset with verification code.

**Request Body:**
```json
{
  "email": "string",
  "verification_code": "string",
  "new_password": "string"
}
```

### Customer Management Endpoints

#### POST /customers
Add a new customer (requires authentication).

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Request Body:**
```json
{
  "name": "string",
  "email": "string",
  "package": "string",
  "sector": "string"
}
```

#### GET /customers
Retrieve all customers (requires authentication).

**Headers:**
```
Authorization: Bearer <jwt_token>
```

## 🧪 Security Testing

### XSS Testing
The project includes both vulnerable and secure versions for educational purposes:

1. **Vulnerable Version**: Demonstrates stored XSS attacks
   ```html
   <!-- Example XSS payload -->
   <script>alert('XSS Vulnerability!')</script>
   ```

2. **Secure Version**: Implements proper input sanitization and output encoding

### SQL Injection Testing
Test SQL injection vulnerabilities:

1. **Vulnerable Endpoints**: Demonstrate SQL injection attacks
   ```sql
   -- Example SQL injection payload
   admin'; DROP TABLE users; --
   ```

2. **Secure Implementation**: Uses parameterized queries and ORM

### Authentication Testing
- Test brute force protection
- Verify password complexity requirements
- Test session management security
- Validate password reset flow

## 📋 Project Requirements

This project fulfills all requirements specified in the cybersecurity course:

### Part A: Secure Development Principles ✅

1. **User Registration System**
   - ✅ User creation with username and email
   - ✅ Complex password requirements (configurable)
   - ✅ PBKDF2-HMAC + Salt password storage
   - ✅ Email validation and storage

2. **Password Change Functionality**
   - ✅ Current password verification
   - ✅ New password complexity validation

3. **Login System**
   - ✅ Username input validation
   - ✅ Password verification
   - ✅ Appropriate user feedback and responses

4. **System Interface**
   - ✅ New customer creation with validation
   - ✅ Customer data display with security measures

5. **Password Reset Flow**
   - ✅ "Forgot Password" functionality
   - ✅ Random value generation and email delivery
   - ✅ SHA-1 verification code implementation
   - ✅ Verification code validation system

### Part B: Security Vulnerabilities & Protections ✅

1. **XSS Protection**
   - ✅ Demonstration of Stored XSS vulnerability
   - ✅ Implementation of character encoding protection
   - ✅ Secure vs vulnerable version comparison

2. **SQL Injection Protection**
   - ✅ SQL injection vulnerability demonstration
   - ✅ Parameterized queries implementation
   - ✅ Stored procedures usage
   - ✅ Secure vs vulnerable version comparison

### Configuration Requirements ✅
- ✅ Password length: 10 characters minimum
- ✅ Password complexity: uppercase, lowercase, digits, special characters
- ✅ Password history: 3 passwords
- ✅ Dictionary-based prevention
- ✅ Login attempt limiting: 3 attempts maximum

## 🎓 Educational Value

This project serves as a comprehensive learning resource for:

- **Secure Web Development**: Implementation of industry-standard security practices
- **Vulnerability Assessment**: Understanding common web application vulnerabilities
- **Defense Strategies**: Learning how to protect against various attack vectors
- **Security Configuration**: Managing security policies through configuration files

## 🚨 Important Security Notice

This project includes both secure and vulnerable versions for educational purposes. The vulnerable version should **NEVER** be used in production environments. Always use the secure implementation for real applications.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

Developed as part of a comprehensive cybersecurity course, demonstrating secure web development principles and common vulnerability patterns.

---

**Note**: This project is designed for educational purposes to demonstrate both secure coding practices and common web vulnerabilities. Use responsibly and always implement proper security measures in production applications.
