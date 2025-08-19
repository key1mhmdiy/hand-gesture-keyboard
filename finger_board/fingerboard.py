import cv2
from cvzone.HandTrackingModule import HandDetector
from time import sleep, time
from collections import deque

# Initialize camera
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open camera.")
    exit()

# Set camera resolution
cap.set(3, 950)  # Width
cap.set(4, 480)  # Height

# Initialize hand detector
# maxHands=1: Detect only one hand
# detectionCon=1: Maximum detection confidence (strict mode)
detector = HandDetector(maxHands=1, detectionCon=1)

# Define keyboard layout
keys = [
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
    ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"],
    ["Space", "Exit", "Undo", "Redo"]  # Special function keys
]

# Default button size
key_w, key_h = 70, 70


class Button:
    """
    A class to represent a virtual keyboard button.
    Handles drawing and visual states (normal, hover, clicked).
    """
    def __init__(self, pos, text, size=(key_w, key_h)):
        self.pos = pos      # (x, y) position of the button
        self.size = size    # (width, height)
        self.text = text    # Button label

    def draw(self, img, hover=False, clicked=False):
        """
        Draw the button on the image with appropriate color based on state.
        :param img: Image to draw on
        :param hover: Whether finger is hovering over the button
        :param clicked: Whether the button is in a clicked state
        :return: Modified image
        """
        x, y = self.pos
        w, h = self.size

        # Determine color based on state
        if clicked:
            color = (0, 255, 0)      # Green for clicked
        elif hover:
            color = (255, 0, 255)    # Magenta for hover
        else:
            color = (100, 100, 100)  # Gray for normal state

        # Draw filled rectangle (button body)
        cv2.rectangle(img, (x, y), (x + w, y + h), color, cv2.FILLED)
        # Draw white border
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 3)

        # Adjust font size based on button width
        font_scale = 1.5 if w < 80 else 2
        font = cv2.FONT_HERSHEY_PLAIN
        # Get size of text to center it
        text_size = cv2.getTextSize(self.text, font, font_scale, 2)[0]
        text_x = x + (w - text_size[0]) // 2  # Center horizontally
        text_y = y + (h + text_size[1]) // 2  # Center vertically
        cv2.putText(img, self.text, (text_x, text_y), font, font_scale, (255, 255, 255), 2)

        return img


# Create list of all buttons based on the keyboard layout
buttonList = []
for i, row in enumerate(keys):
    for j, key in enumerate(row):
        # Normal spacing between keys
        spacing = 11

        # Increase spacing for the last row (special keys)
        if i == 3:  # Last row
            spacing = 90  # Adjust as needed for better visual layout

        x = 50 + j * (key_w + spacing)
        y = 50 + i * (key_h + 20)

        # Wider buttons for special keys
        size = (key_w * 2, key_h) if key in ["Space", "Exit", "Undo", "Redo"] else (key_w, key_h)

        buttonList.append(Button((x, y), key, size))

# Variables for typing and interaction
finalText = ""           # Current typed text
hoveredButton = None     # Button currently being hovered
hoverStartTime = 0       # Time when hover started
hoverDelay = 1.0         # Time required to "click" by hovering (seconds)
lastClickTime = 0        # Last time a button was clicked
clickCooldown = 1.0      # Prevent rapid repeated clicks

# Undo/Redo history (stores up to 50 previous states)
history = deque(maxlen=50)
historyPointer = -1      # Points to current position in history


def add_to_text(char):
    """
    Append a character to the final text and update history.
    Clears redo stack if typing after undo.
    """
    global finalText, history, historyPointer
    # Clear future states if typing after undo
    while historyPointer < len(history) - 1:
        history.pop()
    finalText += char
    history.append(finalText)
    historyPointer = len(history) - 1


def undo():
    """
    Undo the last action by going back one step in history.
    Even deletes first character if needed.
    """
    global finalText, historyPointer, history
    if history:
        if historyPointer > 0:
            historyPointer -= 1
            finalText = history[historyPointer]
        else:
            # If pointer is at 0, clear everything
            historyPointer = -1
            finalText = ""


def redo():
    """
    Redo the next action if available in history.
    """
    global finalText, historyPointer, history
    if history and historyPointer < len(history) - 1:
        historyPointer += 1
        finalText = history[historyPointer]


# Main loop
try:
    while True:
        success, img = cap.read()
        if not success or img is None:
            print("Failed to capture image from camera.")
            break

        try:
            # Find and draw hand landmarks
            img = detector.findHands(img)
            # Get landmark positions (without drawing)
            lmList, bboxInfo = detector.findPosition(img, draw=False)
        except Exception as e:
            print(f"Error in hand detection: {e}")
            continue

        # Reset hovered button
        hoveredButton = None
        if lmList and len(lmList) > 8:
            x8, y8 = lmList[8]  # Tip of the index finger
            current_time = time()

            # Check if index finger is over any button
            for button in buttonList:
                x, y = button.pos
                w, h = button.size
                if x < x8 < x + w and y < y8 < y + h:
                    hoveredButton = button
                    # Draw button in hover state
                    img = button.draw(img, hover=True)

                    # Check if hover time exceeds delay AND cooldown is over
                    if (current_time - hoverStartTime) > hoverDelay and \
                       (current_time - lastClickTime) > clickCooldown:
                        lastClickTime = current_time
                        text = button.text

                        # Handle special keys
                        if text == "Space":
                            add_to_text(" ")
                        elif text == "Exit":
                            print("Exiting...")
                            exit()
                        elif text == "Undo":
                            undo()
                        elif text == "Redo":
                            redo()
                        else:
                            add_to_text(text)  # Regular key

                        hoverStartTime = current_time  # Reset hover timer after click
                    break
            else:
                # If no button is hovered, reset hover timer
                hoverStartTime = time()
        else:
            # If no hand detected, reset hover timer
            hoverStartTime = time()

        # Draw all non-hovered buttons
        for button in buttonList:
            if button != hoveredButton:
                img = button.draw(img)

        # Draw the text output box
        cv2.rectangle(img, (50, 400), (670, 450), (175, 0, 175), cv2.FILLED)
        cv2.putText(img, finalText, (60, 435), cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 3)

        # Show the final image
        cv2.imshow("Hand Typing Keyboard", img)

        # Press 'q' to exit manually
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    # Release resources
    cap.release()
    cv2.destroyAllWindows()