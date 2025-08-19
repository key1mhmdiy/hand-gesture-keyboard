# ✋ Hand Gesture Keyboard

A virtual keyboard controlled entirely by **hand gestures** using computer vision!  
Point your index finger and hover over keys to type — no physical touch needed.  
Perfect for fun projects, accessibility tools, or learning OpenCV and hand tracking.

![Demo](demo.gif) <!-- Replace with your actual GIF or screenshot -->

## 🚀 Overview

This project turns your webcam into a **touchless typing interface**:
- Detects your hand using **MediaPipe via `cvzone`**
- Tracks the index finger tip (landmark 8)
- Simulates keypresses by **hovering** over virtual keys
- Supports **Undo**, **Redo**, **Space**, and **Exit**
- Text appears in real-time on screen

Great for:
- Learning hand tracking
- Building gesture-based UIs
- Accessibility experiments
- Cool demos for friends 😎

---

## 📦 Features

- ✅ Real-time hand detection
- 🔍 Index finger tracking
- ⌨️ Virtual keyboard with hover typing (1-second delay)
- 🔁 Undo / Redo functionality
- 🚪 "Exit" button to close the app
- 🧠 Built-in history system
- 🖼️ Clean OpenCV interface

---

## 🛠️ Requirements

- Python 3.6+
- OpenCV (`cv2`)
- `cvzone` (for hand detection)
- MediaPipe (used by `cvzone` under the hood)

Install dependencies:
```bash
pip install opencv-python cvzone