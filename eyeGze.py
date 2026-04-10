import cv2
import numpy as np
import mediapipe as mp

# Initialize MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True, min_detection_confidence=0.5, min_tracking_confidence=0.5)

cam = cv2.VideoCapture(0)

# Set up the internal resolution for crisp text rendering
INTERNAL_W, INTERNAL_H = 1280, 720

# UI & Movement Settings
circle_radius = 20
circle_x = INTERNAL_W // 2           
circle_y = 75 
speed = 15 

# Keyboard States and Data
state = "MAIN" 
left_alphabets = ["A","B","C","D","E","F","G","H","I","J","K","L","M"]
right_alphabets = ["N","O","P","Q","R","S","T","U","V","W","X","Y","Z"]
typed_text = ""

# Blink Detection Variables
blink_counter = 0
blink_threshold = 0.15  
frames_to_trigger = 3   

# Setup Fullscreen Window
cv2.namedWindow("Eye Tracker UI", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("Eye Tracker UI", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

print("Starting AAC Eye Tracker with Central HUD...")
print("Look left/right to move. The center box shows your current selection.")
print("Press ESC to quit. Press 'C' to clear typed text manually.")
print("-" * 50)

while True:
    ret, frame = cam.read()
    if not ret: break
        
    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (INTERNAL_W, INTERNAL_H))
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    results = face_mesh.process(rgb_frame)

    # --- TRACKING LOGIC ---
    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark

        iris_x = int(landmarks[473].x * INTERNAL_W)
        left_corner_x = int(landmarks[362].x * INTERNAL_W)
        right_corner_x = int(landmarks[263].x * INTERNAL_W)
        top_eyelid_y = int(landmarks[386].y * INTERNAL_H)
        bottom_eyelid_y = int(landmarks[374].y * INTERNAL_H)
        
        # 1. CALCULATE EYE OPENNESS FIRST
        eye_width = right_corner_x - left_corner_x + 1e-6
        eye_height = bottom_eyelid_y - top_eyelid_y
        eye_aspect_ratio = eye_height / eye_width

        # 2. THE PRE-BLINK FREEZE & MOVEMENT
        if eye_aspect_ratio > 0.22:
            horizontal_ratio = (iris_x - left_corner_x) / eye_width

            if horizontal_ratio < 0.44:
                circle_x -= speed  
            elif horizontal_ratio > 0.57:
                circle_x += speed  

            circle_x = max(circle_radius, min(INTERNAL_W - circle_radius, circle_x))

        # 3. BLINK DETECTION & CLICK LOGIC
        if eye_aspect_ratio < blink_threshold:
            blink_counter += 1
        else:
            if blink_counter >= frames_to_trigger:
                
                if state == "MAIN":
                    bin_width = INTERNAL_W / 5
                    hover_index = int(circle_x / bin_width)
                    
                    if hover_index == 0:
                        typed_text += " "            
                    elif hover_index == 4:
                        typed_text = typed_text[:-1] 
                    elif hover_index == 1:
                        state = "LEFT_HALF"
                    elif hover_index == 2:
                        pass                         
                    elif hover_index == 3:
                        state = "RIGHT_HALF"
                
                elif state in ["LEFT_HALF", "RIGHT_HALF"]:
                    if state == "LEFT_HALF":
                        active_items = ["< BACK"] + left_alphabets[:6] + [""] + left_alphabets[6:]
                    else:
                        active_items = ["< BACK"] + right_alphabets[:6] + [""] + right_alphabets[6:]
                        
                    bin_width = INTERNAL_W / len(active_items)
                    hover_index = int(circle_x / bin_width)
                    hover_index = max(0, min(hover_index, len(active_items) - 1)) 
                    
                    selected_item = active_items[hover_index]
                    
                    if selected_item == "< BACK":
                        state = "MAIN"
                    elif selected_item == "":
                        pass 
                    else:
                        typed_text += selected_item
                        state = "MAIN" 
                        
            blink_counter = 0

        # Draw a tiny marker on the eye
        cv2.circle(frame, (iris_x, int(landmarks[473].y * INTERNAL_H)), 3, (0, 255, 255), -1)

    # --- RENDER THE UI ---
    
    # 1. Draw Keyboard Bar at the TOP (0 to 150)
    cv2.rectangle(frame, (0, 0), (INTERNAL_W, 150), (20, 20, 20), -1)

    # 2. Draw Typed Text Bar at the BOTTOM
    cv2.rectangle(frame, (0, INTERNAL_H - 100), (INTERNAL_W, INTERNAL_H), (30, 30, 30), -1)
    display_text = typed_text + "_" if (cv2.getTickCount() / cv2.getTickFrequency()) % 1.0 > 0.5 else typed_text
    cv2.putText(frame, display_text, (30, INTERNAL_H - 30), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4)

    # --- RENDER KEYBOARD STATES ---
    current_hover_text = "" # We will figure out what text to display in the central HUD here

    if state == "MAIN":
        main_labels = ["SPACE", "A - M", "BUFFER", "N - Z", "DEL"]
        bin_width = INTERNAL_W / 5
        hover_index = int(circle_x / bin_width)
        current_hover_text = main_labels[hover_index]
        
        for i, label in enumerate(main_labels):
            box_x_start = int(i * bin_width)
            box_x_end = int((i + 1) * bin_width)
            
            if i == hover_index and label != "BUFFER":
                cv2.rectangle(frame, (box_x_start, 0), (box_x_end, 150), (70, 70, 70), -1)
            
            if label == "BUFFER":
                cv2.rectangle(frame, (box_x_start, 0), (box_x_end, 150), (10, 10, 10), -1)

            cv2.line(frame, (box_x_end, 0), (box_x_end, 150), (50, 50, 50), 2)
            
            text_scale = 1.2 if label in ["SPACE", "DEL", "BUFFER"] else 1.8
            color = (0, 0, 255) if label == "DEL" else (255, 200, 0) if label == "SPACE" else (100, 100, 100) if label == "BUFFER" else (255, 255, 255)

            text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 3)[0]
            text_x = box_x_start + (int(bin_width) - text_size[0]) // 2
            text_y = 75 + text_size[1] // 2 
            
            cv2.putText(frame, label, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, text_scale, color, 3)

    elif state in ["LEFT_HALF", "RIGHT_HALF"]:
        if state == "LEFT_HALF":
            active_items = ["< BACK"] + left_alphabets[:6] + [""] + left_alphabets[6:]
        else:
            active_items = ["< BACK"] + right_alphabets[:6] + [""] + right_alphabets[6:]
            
        bin_width = INTERNAL_W / len(active_items)
        hover_index = int(circle_x / bin_width)
        hover_index = max(0, min(hover_index, len(active_items) - 1))
        
        current_hover_text = active_items[hover_index]
        if current_hover_text == "":
            current_hover_text = "BUFFER"

        for i, item in enumerate(active_items):
            box_x_start = int(i * bin_width)
            box_x_end = int((i + 1) * bin_width)
            
            if i == hover_index and item != "":
                cv2.rectangle(frame, (box_x_start, 0), (box_x_end, 150), (70, 70, 70), -1)
                
            if item == "":
                cv2.rectangle(frame, (box_x_start, 0), (box_x_end, 150), (10, 10, 10), -1)
            
            cv2.line(frame, (box_x_end, 0), (box_x_end, 150), (50, 50, 50), 2)
            
            if item != "":
                text_scale = 0.8 if item == "< BACK" else 1.5
                text_size = cv2.getTextSize(item, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 3)[0]
                text_x = box_x_start + (int(bin_width) - text_size[0]) // 2
                text_y = 75 + text_size[1] // 2 
                
                color = (0, 200, 255) if item == "< BACK" else (255, 255, 255)
                cv2.putText(frame, item, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, text_scale, color, 3)

    # Render the tracking circle
    cv2.circle(frame, (circle_x, circle_y), circle_radius, (0, 0, 255), -1)

    # --- RENDER CENTRAL HEADS UP DISPLAY (HUD) ---
    if current_hover_text:
        hud_w, hud_h = 240, 120
        hud_x = (INTERNAL_W - hud_w) // 2
        hud_y = 170 # Placed directly beneath the top 150px keyboard
        
        # Draw HUD Background and Yellow Border
        cv2.rectangle(frame, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (40, 40, 40), -1)
        cv2.rectangle(frame, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (0, 255, 255), 3) 
        
        # Format HUD Text
        text_scale = 3.0 if current_hover_text not in ["< BACK", "SPACE", "BUFFER", "A - M", "N - Z", "DEL"] else 1.2
        color = (255, 255, 255)
        
        if current_hover_text == "DEL": color = (0, 0, 255)
        elif current_hover_text == "SPACE": color = (255, 200, 0)
        elif current_hover_text in ["< BACK", "BUFFER"]: color = (150, 150, 150)
        
        text_size = cv2.getTextSize(current_hover_text, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 4)[0]
        text_x = hud_x + (hud_w - text_size[0]) // 2
        text_y = hud_y + (hud_h + text_size[1]) // 2
        
        cv2.putText(frame, current_hover_text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, text_scale, color, 4)

    # Show Final Image
    cv2.imshow("Eye Tracker UI", frame)

    # Keyboard Controls
    key = cv2.waitKey(1) & 0xFF
    if key == 27: 
        break
    elif key == ord('c'): 
        typed_text = ""

cam.release()
cv2.destroyAllWindows()
