# Sports Talent Assessment Platform - MVP Documentation

## Overview
This MVP demonstrates an AI-powered mobile platform for democratizing sports talent assessment in India. The system allows athletes to record videos of their fitness tests, which are then analyzed using AI/ML techniques to provide instant performance metrics.

## System Architecture

### Components
1. **Backend API Server** (Flask/Python)
   - Handles athlete registration
   - Manages video uploads
   - Stores assessment data
   - Provides RESTful APIs

2. **AI Analysis Module** (OpenCV/MediaPipe)
   - Analyzes fitness test videos
   - Counts sit-ups
   - Measures vertical jump height
   - Tracks shuttle run timing
   - Provides confidence scores

3. **Mobile App** (HTML5/JavaScript - Web Version)
   - Athlete registration
   - Video recording interface
   - Test selection
   - Results display

4. **Admin Dashboard** (HTML/JavaScript)
   - View registered athletes
   - Monitor assessments
   - Leaderboard display
   - Performance analytics

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Modern web browser (Chrome/Firefox recommended)
- Webcam/camera for video recording

### Quick Start
1. Navigate to the project directory:
   ```
   cd C:\Users\Samarth_Ad\Desktop\College\SEM-5\SIH\test\sports-talent-mvp
   ```

2. Run the startup script:
   ```
   start_mvp.bat
   ```

### Manual Setup
1. Install Python dependencies:
   ```
   cd backend
   pip install -r requirements.txt
   ```

2. Start the backend server:
   ```
   python app.py
   ```

3. Open the admin dashboard:
   - Open `admin-dashboard/index.html` in a browser

4. Open the mobile app:
   - Open `mobile-app/index.html` in a browser
   - For best experience, use browser's mobile view (F12 → Toggle device toolbar)

## Features Implemented

### For Athletes
- **Registration**: Create athlete profile with personal details
- **Video Recording**: Record fitness test videos directly from the app
- **Test Types**:
  - Sit-ups: AI counts repetitions
  - Vertical Jump: Measures jump height
  - Shuttle Run: Tracks completion time
- **Results**: View performance metrics and verification status
- **Profile Management**: Personal dashboard with test history

### For Administrators
- **Athlete Management**: View all registered athletes
- **Assessment Monitoring**: Track completed assessments
- **Leaderboard**: See top performers for each test
- **Analytics Dashboard**: 
  - Total athletes registered
  - Daily assessments
  - Verified tests count
  - Geographic distribution

### AI/ML Features
- **Pose Detection**: Uses MediaPipe for body tracking
- **Movement Analysis**: 
  - Counts exercise repetitions
  - Measures jump heights
  - Detects direction changes
- **Verification System**: Confidence scoring for test validity
- **Cheat Detection**: Basic anomaly detection in movements

## API Endpoints

### Registration
```
POST /api/register
Body: {name, email, phone, age, gender, state, district}
```

### Video Upload
```
POST /api/upload-video
Form Data: video file, athlete_id, test_type
```

### Get Athletes
```
GET /api/athletes
Returns: List of all registered athletes
```

### Get Assessments
```
GET /api/assessments/<athlete_id>
Returns: Assessment history for an athlete
```

### Get Leaderboard
```
GET /api/leaderboard/<test_type>
Returns: Top 10 performers for a test
```

## Testing the MVP

### Test Flow
1. **Register an Athlete**:
   - Open mobile app
   - Fill registration form
   - Submit to create profile

2. **Record a Test**:
   - Select a fitness test
   - Grant camera permissions
   - Follow on-screen instructions
   - Record your performance
   - View instant results

3. **Admin Monitoring**:
   - Open admin dashboard
   - View registered athletes
   - Check leaderboard
   - Monitor real-time stats

### Sample Test Data
For testing without actual video recording, the app includes mock data:
- Sit-ups: 25 reps
- Vertical Jump: 45 cm
- Shuttle Run: 12.5 seconds

## Technical Details

### Video Analysis Algorithm
1. **Frame Extraction**: Video processed frame by frame
2. **Pose Detection**: MediaPipe identifies body landmarks
3. **Movement Tracking**: Calculates positions and angles
4. **Performance Metrics**: Derives test-specific measurements
5. **Confidence Scoring**: Evaluates detection quality

### Database Schema
- **Athletes Table**: Personal information, registration date
- **Assessments Table**: Test results, video paths, verification status

## Future Enhancements

### Mobile App
- Native React Native app for Android/iOS
- Offline video analysis capability
- Multi-language support
- Social sharing features

### AI/ML Improvements
- Advanced cheat detection using anomaly detection
- Form correction suggestions
- Age/gender-specific benchmarking
- Performance prediction models

### Backend Enhancements
- Cloud storage integration (AWS S3/Azure Blob)
- Real-time video streaming analysis
- Batch processing for multiple videos
- Advanced analytics and reporting

### Admin Features
- Detailed athlete profiles
- Custom assessment criteria
- Export functionality (CSV/PDF)
- Role-based access control

## Known Limitations (MVP)
1. Web-based mobile app (not native)
2. Basic AI analysis (simplified algorithms)
3. Local storage only (no cloud integration)
4. Limited to 3 test types
5. No real video upload to backend (uses mock data for demo)

## Security Considerations
- Add authentication/authorization
- Implement data encryption
- Secure API endpoints
- Video privacy protection
- GDPR compliance for data handling

## Performance Optimization
- Implement video compression
- Use WebWorkers for processing
- Add caching mechanisms
- Optimize AI model size
- Implement progressive loading

## Support & Troubleshooting

### Common Issues
1. **Camera not working**: Check browser permissions
2. **Backend not starting**: Ensure Python dependencies installed
3. **Dashboard not loading data**: Verify backend is running on port 5000

### Contact
For issues or questions about this MVP, please refer to the project documentation or contact the development team.

## License
This MVP is for demonstration purposes only as part of the SIH (Smart India Hackathon) initiative.