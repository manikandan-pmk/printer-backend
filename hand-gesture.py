import urllib.request
import os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# --- 1. AUTO-DOWNLOAD THE AI MODEL ---
model_path = 'hand_landmarker.task'
if not os.path.exists(model_path):
    print("Downloading the MediaPipe hand model...")
    url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    urllib.request.urlretrieve(url, model_path)
    print("✅ Download complete!")

# --- 2. SET UP THE NEW TASKS API ---
base_options = python.BaseOptions(model_asset_path=model_path)
options = vision.HandLandmarkerOptions(
    base_options=base_options, 
    num_hands=2,
    min_hand_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
detector = vision.HandLandmarker.create_from_options(options)

# --- 3. OUR CUSTOM DRAWING FUNCTION ---
# We define the skeleton ourselves! These are the pairs of joints that connect.
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),       # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),       # Index Finger
    (5, 9), (9, 10), (10, 11), (11, 12),  # Middle Finger
    (9, 13), (13, 14), (14, 15), (15, 16),# Ring Finger
    (13, 17), (17, 18), (18, 19), (19, 20),# Pinky Finger
    (0, 17)                               # Palm base
]

def draw_custom_skeleton(image, detection_result):
    annotated_image = np.copy(image)
    height, width, _ = annotated_image.shape
    
    for hand_landmarks in detection_result.hand_landmarks:
        pixel_landmarks = []
        
        # Step A: Convert the AI's percentage coordinates to exact screen pixels
        for landmark in hand_landmarks:
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            pixel_landmarks.append((x, y))
            
            # Draw a green dot on the joint
            cv2.circle(annotated_image, (x, y), 5, (0, 255, 0), -1)
            
        # Step B: Draw the connecting lines based on our skeleton map
        for connection in HAND_CONNECTIONS:
            start_point = pixel_landmarks[connection[0]]
            end_point = pixel_landmarks[connection[1]]
            cv2.line(annotated_image, start_point, end_point, (0, 200, 0), 2)
            
    return annotated_image

# --- 4. TURN ON THE WEBCAM ---
cap = cv2.VideoCapture(0)
print("📷 Webcam active! Show your hand to the camera. (Press 'q' to quit)")

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1) # Mirror the camera
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)

    # Detect hands
    detection_result = detector.detect(mp_image)

    # If a hand is found, draw our custom skeleton on it!
    if detection_result.hand_landmarks:
        img = draw_custom_skeleton(img, detection_result)
    
    # Show the window
    cv2.imshow("Hand Tracking AI", img)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()