import cv2
import numpy as np
import os

def get_average_line(indices):
    """ Get the average index of consecutive lines """
    return int(np.mean(indices))

def segment_words(image):
    """ Perform word segmentation based on imaginary vertical lines """
    height, width = image.shape
    words = []  # Store detected word boundaries
    potential_borders = []  # Store indices of lines passing through one color

    for x in range(width):
        col = image[:, x]  # Extract a single column (vertical line)

        # Check if the column contains only one unique color
        if len(np.unique(col)) == 1:
            potential_borders.append(x)
        else:
            if len(potential_borders) >= 15:  # Adjust threshold here
                avg_border = get_average_line(potential_borders)
                words.append(avg_border)
            potential_borders = []  # Reset for next group

    # Ensure the last border is included
    if potential_borders:
        avg_border = get_average_line(potential_borders)
        words.append(avg_border)
    
    # Add the right boundary of the image to ensure the last word is saved
    words.append(width)

    return words

def find_horizontal_boundaries(word_img):
    """ Find the upper and lower boundaries of a word image """
    height, width = word_img.shape
    upper_boundary = 0
    lower_boundary = height - 1

    # Find the upper boundary
    for y in range(height):
        if len(np.unique(word_img[y, :])) > 1:  # Check for color change
            upper_boundary = y - 1
            break

    # Find the lower boundary
    for y in range(height - 1, -1, -1):
        if len(np.unique(word_img[y, :])) > 1:  # Check for color change
            lower_boundary = y + 1
            break

    return upper_boundary, lower_boundary

def find_vertical_boundaries(word_img):
    """ Find the left and right boundaries of a word image """
    height, width = word_img.shape
    left_boundary = 0
    right_boundary = width - 1

    # Find the left boundary
    for x in range(width):
        if len(np.unique(word_img[:, x])) > 1:  # Check for color change
            left_boundary = x - 1
            break

    # Find the right boundary
    for x in range(width - 1, -1, -1):
        if len(np.unique(word_img[:, x])) > 1:  # Check for color change
            right_boundary = x + 1
            break

    return left_boundary, right_boundary

def crop_word_image(word_img):
    """ Crop the word image to remove excess borders """
    upper, lower = find_horizontal_boundaries(word_img)
    left, right = find_vertical_boundaries(word_img)
    return word_img[upper + 1:lower, left + 1:right]

def invert_colors(image):
    """ Invert the colors of the image """
    return cv2.bitwise_not(image)

def save_word_images(image, words, uncropped_output_dir, cropped_output_dir, line_number):
    """ Save segmented word images in both uncropped and cropped formats """
    if not os.path.exists(uncropped_output_dir):
        os.makedirs(uncropped_output_dir)
    if not os.path.exists(cropped_output_dir):
        os.makedirs(cropped_output_dir)

    for i in range(len(words) - 1):
        # Extract each word region between consecutive boundaries
        word_img = image[:, words[i]:words[i + 1]]
        # Crop the image to remove excess borders
        cropped_word_img = crop_word_image(word_img)

        # Invert colors of both uncropped and cropped images
        inverted_word_img = invert_colors(word_img)
        inverted_cropped_word_img = invert_colors(cropped_word_img)

        # Save the uncropped and cropped images with line number in the filename
        cv2.imwrite(f"{uncropped_output_dir}/line_{line_number}_word_{i + 1}.png", inverted_word_img)
        cv2.imwrite(f"{cropped_output_dir}/line_{line_number}_word_{i + 1}_cropped.png", inverted_cropped_word_img)

def remove_white_word_images(output_dir):
    """ Remove images that are completely white from the specified directory """
    for filename in os.listdir(output_dir):
        file_path = os.path.join(output_dir, filename)
        if filename.endswith('.png'):  # Check for PNG files
            img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
            if img is not None and np.count_nonzero(img == 255) == img.size:  # Check if the image is white
                os.remove(file_path)
                print(f"Removed white image: {filename}")

# Example usage
segmented_lines_dir = "C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_lines"  # Directory containing segmented line images
uncropped_output_words_dir = "C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_uncropped"  # Directory to save uncropped word images
cropped_output_words_dir = "C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_cropped"  # Directory to save cropped word images

print(os.listdir(segmented_lines_dir))

# Process each segmented line
for line_number, line_file in enumerate(os.listdir(segmented_lines_dir), start=1):
    line_path = os.path.join(segmented_lines_dir, line_file)

    # Read the already processed line image
    line_image = cv2.imread(line_path, cv2.IMREAD_GRAYSCALE)  # Assuming line images are saved as grayscale

    # Step 2: Perform word segmentation
    words = segment_words(line_image)
    print(f"Detected word boundaries for {line_file}: {words}")

    # Step 3: Save each segmented word as a separate image with line number
    save_word_images(line_image, words, uncropped_output_words_dir, cropped_output_words_dir, line_number)
    print(f"Word images saved to '{uncropped_output_words_dir}' and '{cropped_output_words_dir}'")

# Step 4: Remove black word images from both directories
remove_white_word_images(uncropped_output_words_dir)
remove_white_word_images(cropped_output_words_dir)
