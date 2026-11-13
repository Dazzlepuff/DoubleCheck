# CSCI 441/541 ? Chess Piece Detection Using CNN

## Project Overview

DoubleCheck is our group project for the CSCI 441/541 Artificial Intelligence and Neural Networks course at St. Cloud State University.

The goal of our project is to research and implement a Convolutional Neural Network (CNN) that can detect chess pieces and locate chessboards in images.

We will use an existing Kaggle dataset containing approximately 10,000 computer-generated chess images. Our team will use the provided images and annotations rather than generate a new training dataset.

## Research Focus

**Domain:** Chess and Computer Vision

**Research Focus:** Object Detection

Our objective is to train a neural network to identify and locate chess pieces in images. Unlike basic image classification, object detection identifies objects and determines their locations using bounding boxes.

Our research questions are:

1. How accurately can a CNN identify and locate the twelve piece classes in synthetic test images and photos of physical chessboards?
2. How does CNN model size affect detection accuracy and prediction speed when models are trained and tested on the same data?

## Dataset

**Dataset:** Chess Pieces and Board Detection (10k images)

**Source:** [Kaggle Dataset](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection)

The dataset contains 10,000 synthetic chess images generated using Blender at 1000 ? 1000 resolution. A SQLite database stores piece type and color labels, bounding boxes, and four labeled board-corner coordinates for each image.

We will divide the data into training, validation, and test sets, keeping related or nearly identical images in the same set to reduce data leakage. A small set of separately labeled real-board photos will be used only for testing.

## Tools and Technologies

- Python and a local development environment
- Convolutional Neural Networks (CNN)
- YOLO Object Detection
- PyTorch / Ultralytics
- Kaggle
- GitHub

## Project Steps

1. Download and examine the chess image dataset.
2. Prepare the images and annotations and create training, validation, and test splits.
3. Research CNN-based object detection techniques.
4. Train small and large versions of the same YOLO model using the same data splits, image size, and training schedule.
5. Test the models on unseen synthetic images and a separate set of real-board photos.
6. Compare detection accuracy and prediction speed and document the results.

## Expected Results

The trained models should be able to locate chess pieces in new images and display bounding boxes around detected objects. This is the first step toward reconstructing a digital board from a photo.

We will evaluate performance using precision, recall, mean Average Precision (mAP), and results for each piece class. We will also measure prediction time on the same hardware to compare model sizes.

## Project Status

**In Progress ? Dataset Selection and Project Setup**

## Team

- Jay Bhatia
- Ashley Bui
- Owen Chilson
- David Devney
- Sahar Atie

St. Cloud State University

CSCI 441/541 ? Artificial Intelligence and Neural Networks
