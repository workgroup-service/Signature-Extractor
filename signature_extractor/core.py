# @author Cursor
"""Core library for extracting signatures with transparent background.

This module is intended to be distributed under the MIT License.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class ExtractionOptions:
    margin: int = 20
    min_component_area: int = 30


def _build_clean_mask(gray: np.ndarray, min_component_area: int) -> np.ndarray:
    """Build a denoised binary mask where signature pixels are 255."""
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    open_kernel = np.ones((2, 2), np.uint8)
    close_kernel = np.ones((2, 2), np.uint8)
    cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, open_kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, close_kernel)

    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(cleaned, connectivity=8)
    filtered = np.zeros_like(cleaned)
    for label_idx in range(1, n_labels):
        area = stats[label_idx, cv2.CC_STAT_AREA]
        if area >= min_component_area:
            filtered[labels == label_idx] = 255
    return filtered


def extract_signature_image(
    input_path: str,
    options: ExtractionOptions = ExtractionOptions(),
) -> np.ndarray:
    """Extract signature and return cropped BGRA image."""
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"画像が見つかりません: {input_path}")

    img = cv2.imread(input_path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"画像を読み込めませんでした: {input_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    clean_mask = _build_clean_mask(gray, min_component_area=options.min_component_area)

    ys, xs = np.where(clean_mask > 0)
    if len(xs) == 0 or len(ys) == 0:
        raise ValueError(
            "サイン領域を検出できませんでした。背景とサインのコントラストが十分か確認してください。"
        )

    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = clean_mask

    x_min, x_max = xs.min(), xs.max()
    y_min, y_max = ys.min(), ys.max()
    h, w = clean_mask.shape
    y1 = max(0, int(y_min) - options.margin)
    y2 = min(h, int(y_max) + options.margin + 1)
    x1 = max(0, int(x_min) - options.margin)
    x2 = min(w, int(x_max) + options.margin + 1)

    return rgba[y1:y2, x1:x2]


def save_signature_image(
    image: np.ndarray,
    output_path: str,
) -> str:
    """Save BGRA image to file and return output path."""
    output_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(output_dir, exist_ok=True)

    if not output_path.lower().endswith(".png"):
        raise ValueError("透過情報を保持するため、出力ファイルは .png を指定してください。")

    if not cv2.imwrite(output_path, image):
        raise IOError(f"画像の保存に失敗しました: {output_path}")
    return output_path


def extract_signature_to_output(
    input_path: str,
    output_dir: str = "output",
    options: ExtractionOptions = ExtractionOptions(),
) -> str:
    """Extract a signature from input and save as PNG under output_dir."""
    input_basename = os.path.splitext(os.path.basename(input_path))[0]
    output_path = os.path.join(output_dir, f"{input_basename}.png")
    result = extract_signature_image(input_path, options=options)
    return save_signature_image(result, output_path)
