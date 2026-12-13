# Chess Management System

A responsive chess club management website built with **Python Flask**, **SQLite**, HTML and CSS.

## Features
- Admin login and logout
- Dashboard with player, tournament and match statistics
- Add and delete players
- Create and delete tournaments
- Schedule matches between two registered players
- Update match results (White wins, Black wins, Draw, Pending)
- SQLite database created automatically on first run
- Responsive layout for desktop and mobile

## Requirements
- Python 3.9 or newer
- pip

## Run locally

### Windows
```bash
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Demo admin login
- Username: `admin`
- Password: `admin123`

Change the demo password and `app.secret_key` before deploying publicly. This project is intended as an academic starter project; add CSRF protection, stronger account management, validation and production server configuration before public deployment.

## GitHub upload
1. Create a new repository on GitHub, for example `chess-management-system`.
2. Extract this ZIP file.
3. Open a terminal in the extracted project folder.
4. Run:
```bash
git init
git add .
git commit -m "Initial Chess Management System"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/chess-management-system.git
git push -u origin main
```
Replace `YOUR-USERNAME` with your GitHub username. Do not upload your virtual environment or `chess.db`; `.gitignore` excludes them.

## Project structure
```text
chess_management_system/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── players.html
│   ├── tournaments.html
│   └── matches.html
└── static/
    └── style.css
```
