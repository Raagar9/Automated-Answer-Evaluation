import numpy as np
import pandas as pd
from tensorflow.keras.layers import StringLookup
from tensorflow import keras
import matplotlib.pyplot as plt
import tensorflow as tf
import os
import sys
import io

# Set the console to UTF-8 encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 

# Set Python's standard output to use UTF-8 encoding
os.environ["PYTHONIOENCODING"] = "utf-8"

# Load your model
model = tf.keras.models.load_model("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\model\\ocr_model_50_epoch.h5")

# Character mappings
AUTOTUNE = tf.data.AUTOTUNE
b = ['L', 'E', '"', '0', '2', 's', 'l', 'w', 'p', 'P', 'H', '/', 'O', 'V', 'f', '!', 'X', 'v', 'M', ':', 'N', '4', '3', "'", 'F', 'J', '(', 'K', '+', 'o', '#', 'I', 'r', '9', ',', '&', '8', 'B', '*', 'Q', 'g', '.', 'W', 'j', 'q', 'm', 'c', '5', ';', '7', 'U', 'h', 'u', 'a', ')', 'R', 'i', 'C', 'z', 'n', '-', 'Y', 'D', 'x', 'd', 'S', 'y', 'Z', 'e', 'k', 'G', '?', 'T', 'A', '6', 't', '1', 'b']
max_len = 21

# Initialize StringLookup layers
char_to_num = StringLookup(vocabulary=b, mask_token=None)
num_to_chars = StringLookup(vocabulary=char_to_num.get_vocabulary(), mask_token=None, invert=True)

# Image processing functions
def distortion_free_resize(image, img_size):
    w, h = img_size
    image = tf.image.resize(image, size=(h, w), preserve_aspect_ratio=True)

    pad_height = h - tf.shape(image)[0]
    pad_width = w - tf.shape(image)[1]

    if pad_height % 2 != 0:
        height = pad_height // 2
        pad_height_top = height + 1
        pad_height_bottom = height
    else:
        pad_height_top = pad_height_bottom = pad_height // 2

    if pad_width % 2 != 0:
        width = pad_width // 2
        pad_width_left = width + 1
        pad_width_right = width
    else:
        pad_width_left = pad_width_right = pad_width // 2

    image = tf.pad(
        image, paddings=[
            [pad_height_top, pad_height_bottom],
            [pad_width_left, pad_width_right],
            [0, 0],
        ],
    )
    image = tf.transpose(image, perm=[1, 0, 2])
    image = tf.image.flip_left_right(image)
    return image

# Constants for image processing
batch_size = 64
padding_token = 99
image_width = 128
image_height = 32

# Preprocessing functions
def preprocess_image(image_path, img_size=(image_width, image_height)):
    image = tf.io.read_file(image_path)
    image = tf.image.decode_png(image, 1)
    image = distortion_free_resize(image, img_size)
    image = tf.cast(image, tf.float32) / 255.0
    return image

def vectorize_label(label):
    label = char_to_num(tf.strings.unicode_split(label, input_encoding="UTF-8"))
    length = tf.shape(label)[0]
    pad_amount = max_len - length
    label = tf.pad(label, paddings=[[0, pad_amount]], constant_values=padding_token)
    return label

def process_images_labels(image_path, label):
    image = preprocess_image(image_path)
    label = vectorize_label(label)
    return {"image": image, "label": label}

def prepare_dataset(image_paths, labels):
    dataset = tf.data.Dataset.from_tensor_slices((image_paths, labels)).map(
        process_images_labels, num_parallel_calls=AUTOTUNE
    )
    return dataset.batch(batch_size).cache().prefetch(AUTOTUNE)

# Prepare test data
detected_words_dir = "C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\segmented_words_cropped"
test_img_paths = [os.path.join(detected_words_dir, img) for img in os.listdir(detected_words_dir) if img.endswith(('.png', '.jpg', '.jpeg'))]

# Replace with your actual labels if available
test_labels_cleaned = ['label' + str(i) for i in range(len(test_img_paths))]

test_ds = prepare_dataset(test_img_paths, test_labels_cleaned)

# Decode predictions
def decode_batch_predictions(pred):
    input_len = np.ones(pred.shape[0]) * pred.shape[1]
    results = keras.backend.ctc_decode(pred, input_length=input_len, greedy=True)[0][0][:, :max_len]
    output_text = []

    for res in results:
        res = tf.gather(res, tf.where(tf.math.not_equal(res, -1)))
        res = tf.strings.reduce_join(num_to_chars(res)).numpy().decode("utf-8")
        output_text.append(res)

    return output_text

# Open a text file to save the predictions
with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\predictions.txt", "w", encoding="utf-8") as f:
    # New text file to save each predicted word one by one
    with open("C:\\CollegeStuff\\TY\\SI\\CP\\Automated Answer Sheet Checking v1\\backend\\data\\individual_predictions.txt", "w", encoding="utf-8") as f_individual:
        all_predictions = ""  # Initialize outside the loop

        for batch in test_ds.take(1):
            batch_images = batch["image"]
            print(f"Batch shape: {batch_images.shape}")

            num_images = batch_images.shape[0]

            preds = model.predict(batch_images)
            pred_texts = decode_batch_predictions(preds)

            for i in range(num_images):
                img = batch_images[i]
                img = tf.image.flip_left_right(img)
                img = tf.transpose(img, perm=[1, 0, 2])
                img = (img * 255.0).numpy().clip(0, 255).astype(np.uint8)
                img = img[:, :, 0]

                title = f"Prediction: {pred_texts[i]}"
                print(title)

                # Concatenate predictions into a single string
                all_predictions += f"{pred_texts[i]} "

                # Save each predicted word individually in the new text file
                f_individual.write(pred_texts[i] + "\n")

        # Write all predictions on the same line in the original file
        f.write(all_predictions.strip())

        print("All Predictions:")
        print(all_predictions.strip())
