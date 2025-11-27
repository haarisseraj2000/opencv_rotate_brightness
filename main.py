import cv2
import numpy as np
import time

def nothing(x):
    pass

def main():
    print("Opening webcam...")
    print("Controls:")
    print("  Trackbars: Adjust Rotation and Brightness")
    print("  'r': Reset controls")
    print("  's': Save current frame")
    print("  'q': Quit")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    window_name = 'Rotate & Brightness'
    cv2.namedWindow(window_name)

    # Create Trackbars
    # Rotation: 0 to 360
    cv2.createTrackbar('Rotation', window_name, 0, 360, nothing)
    # Brightness: 0 to 200 (mapped to -100 to 100)
    cv2.createTrackbar('Brightness', window_name, 100, 200, nothing)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Get current positions of trackbars
        angle = cv2.getTrackbarPos('Rotation', window_name)
        brightness_val = cv2.getTrackbarPos('Brightness', window_name)
        
        # Map brightness from 0-200 to -100 to 100
        brightness = brightness_val - 100

        # 1. Apply Brightness
        if brightness != 0:
            if brightness > 0:
                shadow = brightness
                highlight = 255
            else:
                shadow = 0
                highlight = 255 + brightness
            alpha_b = (highlight - shadow)/255
            gamma_b = shadow
            
            # Simple addition/subtraction is often more intuitive for "brightness" than alpha blending
            # Let's use cv2.add/subtract for a direct offset
            if brightness > 0:
                matrix = np.ones(frame.shape, dtype="uint8") * brightness
                frame = cv2.add(frame, matrix)
            else:
                matrix = np.ones(frame.shape, dtype="uint8") * abs(brightness)
                frame = cv2.subtract(frame, matrix)

        # 2. Apply Rotation
        if angle != 0:
            (h, w) = frame.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            frame = cv2.warpAffine(frame, M, (w, h))

        cv2.imshow(window_name, frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break
        elif key == ord('s'):
            timestamp = int(time.time())
            filename = f"capture_rot{angle}_bright{brightness}_{timestamp}.jpg"
            cv2.imwrite(filename, frame)
            print(f"Saved {filename}")
        elif key == ord('r'):
            cv2.setTrackbarPos('Rotation', window_name, 0)
            cv2.setTrackbarPos('Brightness', window_name, 100)
            print("Reset controls")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
