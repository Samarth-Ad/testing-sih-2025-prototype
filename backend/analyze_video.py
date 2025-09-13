import cv2
import mediapipe as mp
import numpy as np
import json
from typing import Dict, Any

# Initialize MediaPipe
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

def analyze_performance(video_path: str, test_type: str) -> Dict[str, Any]:
    """
    Analyze athletic performance from video
    
    Args:
        video_path: Path to the video file
        test_type: Type of fitness test (sit_ups, vertical_jump, shuttle_run)
    
    Returns:
        Dictionary with analysis results
    """
    
    if test_type == 'sit_ups':
        return analyze_situps(video_path)
    elif test_type == 'vertical_jump':
        return analyze_vertical_jump(video_path)
    elif test_type == 'shuttle_run':
        return analyze_shuttle_run(video_path)
    else:
        return {
            'value': 0,
            'unit': 'unknown',
            'is_verified': False,
            'confidence': 0,
            'metadata': {'error': 'Unknown test type'}
        }

def analyze_situps(video_path: str) -> Dict[str, Any]:
    """Analyze sit-ups from video using pose detection"""
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        return {
            'value': 0,
            'unit': 'reps',
            'is_verified': False,
            'confidence': 0,
            'metadata': {'error': 'Could not open video file'}
        }
    
    situp_count = 0
    is_down = False
    confidence_scores = []
    
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as pose:
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)
            
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                
                # Get key body points
                left_shoulder = landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER]
                right_shoulder = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER]
                left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
                right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
                left_knee = landmarks[mp_pose.PoseLandmark.LEFT_KNEE]
                right_knee = landmarks[mp_pose.PoseLandmark.RIGHT_KNEE]
                
                # Calculate average shoulder and hip positions
                shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
                hip_y = (left_hip.y + right_hip.y) / 2
                knee_y = (left_knee.y + right_knee.y) / 2
                
                # Calculate torso angle (simplified)
                torso_angle = abs(shoulder_y - hip_y)
                
                # Detect sit-up motion (shoulders moving up towards knees)
                if shoulder_y > knee_y - 0.15 and not is_down:  # Person is down
                    is_down = True
                elif shoulder_y < knee_y - 0.3 and is_down:  # Person completed sit-up
                    situp_count += 1
                    is_down = False
                    confidence_scores.append(max(left_shoulder.visibility, right_shoulder.visibility))
    
    cap.release()
    
    avg_confidence = np.mean(confidence_scores) if confidence_scores else 0
    
    return {
        'value': situp_count,
        'unit': 'reps',
        'is_verified': avg_confidence > 0.7,
        'confidence': float(avg_confidence),
        'metadata': {
            'total_frames_analyzed': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'detection_method': 'mediapipe_pose'
        }
    }

def analyze_vertical_jump(video_path: str) -> Dict[str, Any]:
    """Analyze vertical jump height from video"""
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        return {
            'value': 0,
            'unit': 'cm',
            'is_verified': False,
            'confidence': 0,
            'metadata': {'error': 'Could not open video file'}
        }
    
    min_hip_y = float('inf')
    max_hip_y = float('-inf')
    confidence_scores = []
    
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as pose:
        
        frame_count = 0
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)
            
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                
                # Get hip positions
                left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
                right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
                
                # Calculate average hip position
                hip_y = (left_hip.y + right_hip.y) / 2
                
                # Track minimum and maximum hip positions
                min_hip_y = min(min_hip_y, hip_y)
                max_hip_y = max(max_hip_y, hip_y)
                
                confidence_scores.append((left_hip.visibility + right_hip.visibility) / 2)
    
    cap.release()
    
    # Calculate jump height in pixels
    jump_height_normalized = max_hip_y - min_hip_y
    
    # Convert to approximate centimeters (assuming average person height)
    # This is a rough estimation - in production, would need calibration
    estimated_jump_cm = jump_height_normalized * 200  # Rough scaling factor
    
    avg_confidence = np.mean(confidence_scores) if confidence_scores else 0
    
    return {
        'value': round(estimated_jump_cm, 1),
        'unit': 'cm',
        'is_verified': avg_confidence > 0.7 and estimated_jump_cm > 10,
        'confidence': float(avg_confidence),
        'metadata': {
            'frames_analyzed': frame_count,
            'normalized_jump_height': float(jump_height_normalized),
            'detection_method': 'mediapipe_pose'
        }
    }

def analyze_shuttle_run(video_path: str) -> Dict[str, Any]:
    """Analyze shuttle run from video"""
    
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        return {
            'value': 0,
            'unit': 'seconds',
            'is_verified': False,
            'confidence': 0,
            'metadata': {'error': 'Could not open video file'}
        }
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # For MVP, we'll estimate based on video duration
    # In production, would track actual movement patterns
    duration_seconds = total_frames / fps if fps > 0 else 0
    
    direction_changes = 0
    prev_x = None
    moving_right = None
    confidence_scores = []
    
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as pose:
        
        frame_count = 0
        while cap.isOpened() and frame_count < total_frames:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Sample every 10th frame for efficiency
            if frame_count % 10 != 0:
                continue
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb_frame)
            
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                
                # Get center of body (average of hips)
                left_hip = landmarks[mp_pose.PoseLandmark.LEFT_HIP]
                right_hip = landmarks[mp_pose.PoseLandmark.RIGHT_HIP]
                
                center_x = (left_hip.x + right_hip.x) / 2
                
                if prev_x is not None:
                    movement = center_x - prev_x
                    
                    # Detect direction changes (shuttle run pattern)
                    if abs(movement) > 0.02:  # Threshold for significant movement
                        if moving_right is None:
                            moving_right = movement > 0
                        elif (movement > 0) != moving_right:
                            direction_changes += 1
                            moving_right = movement > 0
                
                prev_x = center_x
                confidence_scores.append((left_hip.visibility + right_hip.visibility) / 2)
    
    cap.release()
    
    avg_confidence = np.mean(confidence_scores) if confidence_scores else 0
    
    return {
        'value': round(duration_seconds, 1),
        'unit': 'seconds',
        'is_verified': avg_confidence > 0.6 and direction_changes >= 2,
        'confidence': float(avg_confidence),
        'metadata': {
            'direction_changes': direction_changes,
            'fps': fps,
            'total_frames': total_frames,
            'detection_method': 'mediapipe_pose'
        }
    }

# Test function for debugging
def test_analysis():
    """Test the analysis functions with a sample video"""
    test_results = {
        'sit_ups': analyze_situps('test_situps.mp4'),
        'vertical_jump': analyze_vertical_jump('test_jump.mp4'),
        'shuttle_run': analyze_shuttle_run('test_shuttle.mp4')
    }
    print(json.dumps(test_results, indent=2))

if __name__ == '__main__':
    # Run test if executed directly
    print("Video Analysis Module Loaded")
    print("Available functions: analyze_performance, analyze_situps, analyze_vertical_jump, analyze_shuttle_run")