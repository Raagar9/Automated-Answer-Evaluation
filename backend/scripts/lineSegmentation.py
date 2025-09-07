import cv2
import numpy as np
import os

def preprocess_image(image_path):
    """ Preprocess the image: Grayscale, Binarization, and Noise Removal """
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)  # Grayscale
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY_INV)  # Binarize (invert: text=white, bg=black)
    return binary

def get_average_line(indices):
    """ Get the average index of consecutive lines """
    return int(np.mean(indices))

def segment_lines(image):
    """ Perform line segmentation based on imaginary horizontal lines """
    height, width = image.shape
    lines = []  # Store detected line boundaries

    potential_borders = []  # Store indices of lines passing through one color

    for y in range(height):
        row = image[y, :]

        # Check if the row contains only one unique color
        if len(np.unique(row)) == 1:
            potential_borders.append(y)
        else:
            if len(potential_borders) >= 1:
                avg_line = get_average_line(potential_borders)
                lines.append(avg_line)
            potential_borders = []

    # Ensure the last line boundary is included
    if potential_borders:
        avg_line = get_average_line(potential_borders)
        lines.append(avg_line)
    
    # Add the bottom boundary of the image to ensure the last line is saved
    lines.append(height)

    return lines

def save_line_images(image, lines, output_dir):
    """ Save segmented line images to a directory """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for i in range(len(lines) - 1):
        # Extract each line region between consecutive boundaries
        line_img = image[lines[i]:lines[i + 1], :]
        cv2.imwrite(f"{output_dir}/line_{i + 1}.png", line_img)

def remove_black_images(output_dir):
    """ Remove images that are completely black from the specified directory """
    for filename in os.listdir(output_dir):
        file_path = os.path.join(output_dir, filename)
        if filename.endswith('.png'):  # Check for PNG files
            img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
            if img is not None and np.count_nonzero(img) == 0:  # Check if the image is black
                os.remove(file_path)
                print(f"Removed black image: {filename}")

# Example usage
image_path = "C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\uploads\\user_answer.png"  # Input image path
output_dir = "C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_lines"  # Directory to save line images

# Step 1: Preprocess the image
binary_image = preprocess_image(image_path)

# Step 2: Perform line segmentation
lines = segment_lines(binary_image)
print(f"Detected line boundaries: {lines}")

# Step 3: Save each segmented line as a separate image
save_line_images(binary_image, lines, output_dir)
print(f"Line images saved to '{output_dir}'")

# Step 4: Remove black images
remove_black_images(output_dir)
