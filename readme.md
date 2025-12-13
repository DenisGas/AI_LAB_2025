Ai Lab 2025

# Animal Image Classifier API (CIFAR-10)

A simple FastAPI-based web service that classifies images of animals (and other objects) using a Convolutional Neural Network trained on the CIFAR-10 dataset.

## Features

- Classifies images from a URL into 10 classes: Airplane, Car, Bird, Cat, Deer, Dog, Frog, Horse, Ship, Truck
- Optional image saving with two modes:
  - `save=solo` – simple processed image with prediction overlay
  - `save=combo` – beautiful combined image (original + processed + results) with customizable design via `design.json`
  - `save=true` or `save=all` – saves both solo and combo
- Results are logged in `results_log.json`
- Interactive Swagger UI at `/docs`

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/animal-classifier-api.git
   cd animal-classifier-api
   ```
````

2. Install dependencies:

   ```bash
   pip install tensorflow fastapi uvicorn[standard] pillow matplotlib requests numpy
   ```

   > Note: Use Python 3.11 or 3.12 (TensorFlow does not support Python 3.13+ yet).

## Usage

1. Train the model (first time only):

   ```bash
   python train.py
   ```

   This trains a CNN on CIFAR-10 and saves it as `animal_model.keras`.

2. Start the API server:

   ```bash
   python -m uvicorn app:app --reload
   ```

3. Open in browser:
   - Swagger UI: http://127.0.0.1:8000/docs
   - Test endpoint example:
     ```
     http://127.0.0.1:8000/classify?url=https://example.com/cat.jpg&save=true
     ```

## Files

- `train.py` – Trains the CNN model on CIFAR-10 and saves `cifar_model.keras`
- `app.py` – FastAPI server with classification endpoint and image saving
- `design.json` – (optional) Design configuration for combo images (change it live – no restart needed!)
- `results_log.json` – Log of all requests (URL, prediction, saved files)
- `result/solo/` – Saved simple prediction images
- `result/combo/` – Saved beautiful combined result images

## Example classes

Airplane, Car, Bird, Cat, Deer, Dog, Frog, Horse, Ship, Truck

Enjoy classifying animals! 🐱🐶🦌🐸

## Preview

![alt text](image.png)

`index.html` show all you photo which you send api (flag save = true)
