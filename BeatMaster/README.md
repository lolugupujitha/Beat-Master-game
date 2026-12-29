# BeatMaster – Music Rhythm Game

This version uses **SQLite** instead of MySQL. SQLite is included with Python, so you do not need to install MySQL Server or a MySQL connector.

## Requirements
- Python 3.10+
- VS Code (recommended)

## Setup

1. Open a terminal in the `BeatMaster` folder (the folder containing `requirements.txt`).
2. Install the Python packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Start the application:

   ```powershell
   python backend/app.py
   ```

4. Open http://127.0.0.1:5000 in your browser.

The application automatically creates `beatmaster.db` and the required tables in the `BeatMaster` folder on first startup.

## Database
The database file is `beatmaster.db`. Do not delete it if you want to keep registered users and saved scores.

## Features
- User registration and login (passwords stored as hashes)
- Music track selection
- Keyboard rhythm gameplay (A/S/D/F)
- Score, accuracy and combo calculation
- Save game sessions to SQLite
- Leaderboard

## OOP concepts
- Classes and objects: `User`, `Player`, `MusicTrack`, `GameSession`
- Inheritance: `Player` extends `User`
- Encapsulation: private score state
- Polymorphism: scoring strategy subclasses
- Abstraction: scoring strategies expose a common interface

This is an educational starter project, not a production-ready service.
