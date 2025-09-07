import os
import cv2
import numpy as np
from collections import defaultdict
from dataclasses import dataclass
from typing import List
from sklearn.cluster import DBSCAN


@dataclass
class BBox:
    x: int
    y: int
    w: int
    h: int


@dataclass
class DetectorRes:
    img: np.ndarray
    bbox: BBox


def detect(img: np.ndarray, kernel_size: int, sigma: float, theta: float, min_area: int) -> List[DetectorRes]:
    """Detect words using a scale-space technique with improved thresholding."""
    assert img.ndim == 2 and img.dtype == np.uint8

    kernel = _compute_kernel(kernel_size, sigma, theta)
    img_filtered = cv2.filter2D(img, -1, kernel, borderType=cv2.BORDER_REPLICATE)

    # Adaptive thresholding to handle varying lighting conditions
    img_thres = 255 - cv2.adaptiveThreshold(img_filtered, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                            cv2.THRESH_BINARY, 11, 2)

    components = cv2.findContours(img_thres, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    res = []
    for c in components:
        if cv2.contourArea(c) < min_area:
            continue
        x, y, w, h = cv2.boundingRect(c)
        crop = img[y:y + h, x:x + w]
        res.append(DetectorRes(crop, BBox(x, y, w, h)))

    return res


def _compute_kernel(kernel_size: int, sigma: float, theta: float) -> np.ndarray:
    """Compute an anisotropic filter kernel."""
    assert kernel_size % 2 == 1

    half_size = kernel_size // 2
    xs = ys = np.linspace(-half_size, half_size, kernel_size)
    x, y = np.meshgrid(xs, ys)

    sigma_y = sigma
    sigma_x = sigma_y * theta

    exp_term = np.exp(-x**2 / (2 * sigma_x) - y**2 / (2 * sigma_y))
    x_term = (x**2 - sigma_x**2) / (2 * np.pi * sigma_x**5 * sigma_y)
    y_term = (y**2 - sigma_y**2) / (2 * np.pi * sigma_y**5 * sigma_x)
    kernel = (x_term + y_term) * exp_term

    return kernel / np.sum(kernel)


def prepare_img(img: np.ndarray, height: int) -> np.ndarray:
    """Convert the image to grayscale and resize it to the given height."""
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h = img.shape[0]
    factor = height / h
    return cv2.resize(img, dsize=None, fx=factor, fy=factor)


def merge_close_boxes(detections: List[DetectorRes], threshold: float = 0.1) -> List[DetectorRes]:
    """Merge close bounding boxes to improve word detection."""
    merged = []
    for det in detections:
        merged = [m for m in merged if not _overlap(det.bbox, m.bbox, threshold)]
        merged.append(det)
    return merged


def _overlap(a: BBox, b: BBox, threshold: float) -> bool:
    """Check if two bounding boxes overlap."""
    xa, ya, wa, ha = a.x, a.y, a.w, a.h
    xb, yb, wb, hb = b.x, b.y, b.w, b.h

    overlap_x = max(0, min(xa + wa, xb + wb) - max(xa, xb))
    overlap_y = max(0, min(ya + ha, yb + hb) - max(ya, yb))
    overlap_area = overlap_x * overlap_y

    union_area = wa * ha + wb * hb - overlap_area
    return (overlap_area / union_area) > threshold


def sort_multiline(detections: List[DetectorRes], max_dist: float = 0.7, min_words_per_line: int = 2) -> List[List[DetectorRes]]:
    """Cluster detections into lines and sort them within each line."""
    lines = _cluster_lines(detections, max_dist, min_words_per_line)
    return [sorted(line, key=lambda det: det.bbox.x + det.bbox.w / 2) for line in lines]


def _cluster_lines(detections: List[DetectorRes], max_dist: float, min_words_per_line: int) -> List[List[DetectorRes]]:
    """Cluster word detections into lines using DBSCAN."""
    num_bboxes = len(detections)
    dist_mat = np.ones((num_bboxes, num_bboxes))

    for i in range(num_bboxes):
        for j in range(i, num_bboxes):
            a, b = detections[i].bbox, detections[j].bbox
            if a.y > b.y + b.h or b.y > a.y + a.h:
                continue
            intersection = min(a.y + a.h, b.y + b.h) - max(a.y, b.y)
            union = a.h + b.h - intersection
            iou = np.clip(intersection / union if union > 0 else 0, 0, 1)
            dist_mat[i, j] = dist_mat[j, i] = 1 - iou

    dbscan = DBSCAN(eps=max_dist, min_samples=min_words_per_line, metric='precomputed').fit(dist_mat)

    clustered = defaultdict(list)
    for i, cluster_id in enumerate(dbscan.labels_):
        if cluster_id != -1:
            clustered[cluster_id].append(detections[i])

    return sorted(clustered.values(), key=lambda line: [det.bbox.y + det.bbox.h / 2 for det in line])


def main(image_path: str):
    """Main function to process an image and detect words."""
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print("Error: Could not load the image.")
        return

    img = prepare_img(img, height=800)

    detections = detect(img, kernel_size=25, sigma=11, theta=2.0, min_area=100)
    merged_detections = merge_close_boxes(detections)

    sorted_lines = sort_multiline(merged_detections)

    output_dir = "detected_words"
    os.makedirs(output_dir, exist_ok=True)

    for line_num, line in enumerate(sorted_lines):
        print(f"Line {line_num + 1}:")
        for word_num, det in enumerate(line):
            x, y, w, h = det.bbox.x, det.bbox.y, det.bbox.w, det.bbox.h
            print(f"  Word {word_num + 1}: (x={x}, y={y}, w={w}, h={h})")

            word_image_path = os.path.join(output_dir, f"word_line{line_num + 1}_word{word_num + 1}.png")
            cv2.imwrite(word_image_path, det.img)


if __name__ == "__main__":
    main("testimg5.png")
