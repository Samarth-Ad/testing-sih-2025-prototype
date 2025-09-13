# Sports Talent Assessment Platform MVP

## Project Structure
```
sports-talent-mvp/
├── backend/                 # Flask API server
│   ├── app.py              # Main application
│   ├── models.py           # Database models
│   ├── routes/             # API routes
│   └── requirements.txt    # Python dependencies
├── mobile-app/             # React Native app
│   ├── src/               # Source code
│   └── package.json       # Node dependencies
├── ai-analysis/           # AI/ML modules
│   ├── video_analyzer.py  # Video analysis scripts
│   └── models/           # ML models
├── admin-dashboard/      # Web dashboard
│   ├── index.html       # Main dashboard
│   └── static/         # CSS/JS files
└── database/          # SQLite database
```

## Features
- Athlete registration and authentication
- Video recording for fitness tests
- AI-powered performance analysis
- Secure data submission
- Admin dashboard for officials

## Tech Stack
- **Mobile**: React Native
- **Backend**: Flask/FastAPI (Python)
- **AI/ML**: OpenCV, MediaPipe, TensorFlow Lite
- **Database**: SQLite (for MVP)
- **Dashboard**: HTML/CSS/JavaScript