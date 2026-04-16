<!-- @author Cursor -->
# Signature Extractor (Qt GUI + Library)

Handwritten signature extractor that removes image background, keeps only signature edges/strokes, and exports transparent PNG output.

This project provides:
- A reusable Python library: `signature_extractor`
- A desktop GUI app built with Qt (`PySide6`)

License: MIT (`LICENSE`)

---

## English

### 1) Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2) Run the GUI

```bash
python main.py
```

### 3) GUI Workflow

1. Click **入力画像を選択** and choose an image.
2. Adjust options:
   - `margin`: crop padding around signature
   - `min_component_area`: minimum connected-component area to keep
3. Click **透過画像を生成**.
   - A temporary PNG is generated in `temp/`.
4. Click **保存**.
   - Finder opens and you choose the final save path.
   - After successful save, temporary image(s) in `temp/` are deleted.
5. If you select a new input image, old temporary image(s) in `temp/` are deleted automatically.

### 4) Use as a Library

```python
from signature_extractor import (
    ExtractionOptions,
    extract_signature_image,
    extract_signature_to_output,
    save_signature_image,
)

# Option A: get RGBA(BGRA in OpenCV) numpy image
options = ExtractionOptions(margin=20, min_component_area=30)
image = extract_signature_image("input.jpg", options=options)
save_signature_image(image, "output/input.png")

# Option B: one-shot save under output directory
saved_path = extract_signature_to_output("input.jpg", output_dir="output", options=options)
print(saved_path)
```

### 5) Public API

- `ExtractionOptions(margin=20, min_component_area=30)`
- `extract_signature_image(input_path, options=...) -> np.ndarray`
- `save_signature_image(image, output_path) -> str`
- `extract_signature_to_output(input_path, output_dir="output", options=...) -> str`

---

## 日本語

### 1) セットアップ

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2) GUI の起動

```bash
python main.py
```

### 3) GUI の使い方

1. **入力画像を選択** で画像を選びます。
2. 必要に応じて以下を調整します。
   - `margin`: サイン周囲の切り抜き余白
   - `min_component_area`: 残す連結成分の最小面積（ノイズ除去用）
3. **透過画像を生成** を押します。
   - 一時ファイルが `temp/` に生成されます。
4. **保存** を押します。
   - Finder が開くので保存先を指定してください。
   - 保存成功後、`temp/` の一時画像は削除されます。
5. 新しい入力画像を選択した時点で、以前の `temp/` 一時画像は自動削除されます。

### 4) ライブラリとして使う

```python
from signature_extractor import (
    ExtractionOptions,
    extract_signature_image,
    extract_signature_to_output,
    save_signature_image,
)

# 方法A: 画像を受け取って保存
options = ExtractionOptions(margin=20, min_component_area=30)
image = extract_signature_image("input.jpg", options=options)
save_signature_image(image, "output/input.png")

# 方法B: 1ステップで output 配下に保存
saved_path = extract_signature_to_output("input.jpg", output_dir="output", options=options)
print(saved_path)
```

### 5) 公開 API

- `ExtractionOptions(margin=20, min_component_area=30)`
- `extract_signature_image(input_path, options=...) -> np.ndarray`
- `save_signature_image(image, output_path) -> str`
- `extract_signature_to_output(input_path, output_dir="output", options=...) -> str`
