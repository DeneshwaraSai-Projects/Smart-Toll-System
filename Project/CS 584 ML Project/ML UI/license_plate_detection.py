# This script detects and extracts license plates from an image using a YOLO model, 
# and then performs Optical Character Recognition (OCR) to extract text from the license plate.

import pytesseract
from ultralytics import YOLO
import os
import numpy as np
import os
import cv2
from PIL import Image
import easyocr

def detect_license_plate(image_path, model_path='license_plate_detector.pt', save_cropped_path='cropped_plate.jpg'):
    """
    Detects license plates in an image, highlights them with bounding boxes, and saves the cropped license plate.

    Args:
        image_path (str): Path to the input image.
        model_path (str): Path to the YOLO model file. Default is 'license_plate_detector.pt'.
        save_cropped_path (str): Path to save the cropped license plate image.

    Returns:
        str: Path to the cropped license plate image if detected, None otherwise.
    """
    yolo = YOLO(model_path)

    results = yolo.predict(source=image_path, save=True, show=False)

    image = Image.open(image_path)

    cropped_plate_path = None

    for result in results:
        boxes = result.boxes  
        confidences = boxes.conf  
        
        for box in boxes.xywh:
            x, y, w, h = box
            xMin = int(x - w / 2)
            yMin = int(y - h / 2)
            xMax = int(x + w / 2)
            yMax = int(y + h / 2)

            print(f"License plate coordinates: {xMin, yMin, xMax, yMax}")

            img = cv2.imread(image_path)
            cv2.rectangle(img, (xMin, yMin), (xMax, yMax), (0, 255, 0), 2)  

            cropped_image = image.crop((xMin, yMin, xMax, yMax))
            cropped_image.save(save_cropped_path)
            cropped_plate_path = save_cropped_path

            break 

    return cropped_plate_path

def perform_ocr(image_path, languages=['en'], display=False):
    """
    Performs OCR on the given image and displays the detected text with bounding boxes.

    Args:
        image_path (str): Path to the input image.
        languages (list): List of languages for OCR. Default is ['en'] for English.
        display (bool): Whether to display the image with bounding boxes. Default is False.

    Returns:
        list: A list of tuples containing detected text, confidence, and bounding box coordinates.
    """
    try:
        reader = easyocr.Reader(languages)
        
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Image not found or unable to read: {image_path}")
        
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = reader.readtext(img_rgb)
        
        for (bbox, text, prob) in results:
            print(f"Detected text: {text} (Confidence: {prob:.2f})")
        
            (top_left, top_right, bottom_right, bottom_left) = bbox
            top_left = tuple(map(int, top_left))
            bottom_right = tuple(map(int, bottom_right))
            cv2.rectangle(img, top_left, bottom_right, (0, 255, 0), 2)
        
        if display:
            pass
        
        return results

    except Exception as e:
        print(f"Error: {e}")
        return []

def main(image_path, model_path='license_plate_detector.pt', languages=['en'], save_cropped_path='cropped_plate.jpg'):
    """
    Main function to detect license plates, crop them, and perform OCR to extract the text.

    Args:
        image_path (str): Path to the input image.
        model_path (str): Path to the YOLO model file. Default is 'license_plate_detector.pt'.
        languages (list): List of languages for OCR. Default is ['en'] for English.
        save_cropped_path (str): Path to save the cropped license plate image.

    Returns:
        str: Detected text from the license plate.
    """
    print("Detecting and cropping license plate...")
    cropped_plate_path = detect_license_plate(image_path, model_path, save_cropped_path)
    
    if not cropped_plate_path:
        print("No license plate detected.")
        return None

    print("Performing OCR...")
    ocr_results = perform_ocr(cropped_plate_path, languages=languages)

    if ocr_results:
        license_plate_text = " ".join([text for (_, text, _) in ocr_results])
        print(f"Detected license plate text: {license_plate_text}")
        return license_plate_text
    else:
        print("No text detected.")
        return None
