# Cat-MSG Backend - Flask REST API Server

![Flask](https://img.shields.io/badge/Flask-2.3.3-green)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey)
![REST API](https://img.shields.io/badge/REST-API-orange)

A complete and scalable backend service for Cat-MSG Messenger built with Flask. This service provides authentication, user management, real-time chat, and file handling capabilities.

## 🚀 Core Features

### 🔐 Email Authentication System
- **Email Registration**: New user registration with email address
- **4-digit Verification Code**: Random code delivery via SMTP
- **Token-based Authentication**: Secure session management with unique tokens
- **Passwordless Login**: No password storage required
- **Account Security**: Rate limiting and brute force protection

### 💬 Real-time Messaging
- **One-to-One Chat**: Private messaging between users
- **Message History**: Complete chat history storage and retrieval
- **User Conversations**: List all active conversations
- **Message Persistence**: All messages stored in SQLite database

### 👥 User Management
- **User Profiles**: Customizable bios and avatars
- **Profile Editing**: Update username, bio, and profile pictures
- **User Search**: Find users by username or email
- **Contact Management**: Easy user discovery and connection

### 📁 File Handling
- **Image Upload**: Profile picture upload with validation
- **File Type Validation**: Support for PNG, JPG, JPEG, GIF formats
- **Secure File Serving**: Protected access to uploaded files
- **Automatic File Management**: Unique filename generation

## 🏗 System Architecture

### Database Models
```python
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    bio = db.Column(db.String(120), default='bio')
    img = db.Column(db.String(120), default='/images/img.jpg')
    active_code = db.Column(db.String(120), unique=True)
    status = db.Column(db.String(120))
    token = db.Column(db.String(120), unique=True)

class Chat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender = db.Column(db.String(120), nullable=False)
    recever = db.Column(db.String(120), nullable=False)
    text = db.Column(db.Text, nullable=False)
