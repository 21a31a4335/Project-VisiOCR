import cv2
import pytesseract
import matplotlib.pyplot as plt
import numpy as np
import os
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

image_file = r"C:\Users\DELL\Desktop\IMG_20230126_093153~2.jpg"
img = cv2.imread(image_file)

def display(image):
    dpi = 80
    height, width = image.shape[:2]

    # What size does the figure need to be in inches to fit the image?
    figsize = width / float(dpi), height / float(dpi)

    # Create a figure of the right size with one axes that takes up the full figure
    fig = plt.figure(figsize=figsize)
    ax = fig.add_axes([0, 0, 1, 1])

    # Hide spines, ticks, etc.
    ax.axis('off')

    # Display the image.
    if len(image.shape) == 2:  # grayscale image
        ax.imshow(image, cmap='gray')
    else:  # color image
        ax.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

    plt.show()

def binarize(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 200, 230, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    return binary

# Binarize the image
binary_image = binarize(img)

def extract_text(image):
    text = pytesseract.image_to_string(image)
    return text

# Display the original image
display(img)

# Display the binarized image
display(binary_image)
extracted_text = extract_text(binary_image)
print("Extracted Text:")
print(extracted_text)