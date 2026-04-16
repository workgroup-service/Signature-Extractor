---
name: signature-extractor-agent
description: Extracts handwritten signatures from images, removes the background to make it transparent, and crops the image to the signature's contours. Use when the user requests to extract a signature, remove a background from a signature, or set up the signature extraction environment.
version: 1.0.1
---

# Signature Extractor Agent

## Instructions

### Step 1: 環境構築 (Environment Setup)
ユーザーからサイン抽出の依頼を受けた際、Python環境に依存関係がインストールされていない場合は、以下の手順でセットアップを行います。

1. 仮想環境の作成と有効化:
   - Mac/Linux: `python3 -m venv venv && source venv/bin/activate`
   - Windows: `python -m venv venv && .\venv\Scripts\activate`
2. ライブラリのインストール:
   - `pip3 install -r requirements.txt` を実行し、`opencv-python` と `numpy` をインストールします。

### Step2: GUIの実行

```bash
python3 main.py