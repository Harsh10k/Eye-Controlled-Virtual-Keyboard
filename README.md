# Eye Controlled Virtual Keyboard
This project is an Augmentative and Alternative Communication (AAC) interface built entirely in Python. It uses a standard webcam and computer vision to allow users with severe motor disabilities (such as ALS, locked-in syndrome, or severe cerebral palsy) to type and communicate using only their eye movements and blinks.

Unlike traditional AAC devices that require expensive infrared hardware ($2,000+), this project democratizes accessibility by running smoothly on low-end webcams using Google's MediaPipe and OpenCV.

## Key Features & Engineering Solutions

Most basic webcam eye-trackers are jittery and cause severe eye strain. This project implements several unique UX and algorithmic defenses to solve the physical realities of human eye tracking:

* **The "Pre-Blink Freeze" (Anti-Deformation Logic):** Eyelid movement physically deforms the shape of the eye, causing cursors to jump right as the user tries to click. This code freezes the cursor's coordinates *before* the eye fully closes, guaranteeing a perfectly stable selection.
* **Top-Mounted Architecture:** Webcams struggle with "eyelid occlusion" when users look down. By locking the interactive UI to the top 150 pixels of the screen, the user is forced to look up directly at the camera lens, yielding dramatically cleaner tracking data.
* **Central Heads-Up Display (HUD):** Solves the "Midas Touch / Peripheral Blindness" problem. When looking hard left or right to move the cursor, users cannot safely look back to the center to see what they are hovering over. The Central HUD places the active selection directly in their peripheral vision.
* **Safe Buffer Zones:** Dedicated "deadzones" in the center of the UI allow the user to rest their eyes and blink normally without accidentally triggering unwanted keystrokes.

---

## Installation

### 1. Prerequisites
You need Python 3.7+ installed on your system. 

### 2. Install Dependencies
Clone this repository and install the required libraries. A `requirements.txt` is provided.

```bash
pip install -r requirements.txt
