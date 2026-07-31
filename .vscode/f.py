import numpy as np
import cv2 as cv
import keras
from keras.models import load_model, Sequential
from keras.layers import Conv2D, MaxPooling2D, Dropout, Flatten, Dense
from keras import datasets, layers, models
import matplotlib.pyplot as plt

(training_images, training_labels), (testing_images, testing_labels) = datasets.cifar10.load_data()
training_images, testing_images = training_images / 255, testing_images / 255

class_name = ['Plane', 'Car', 'Bird', 'Cat', 'Deer', 'Dog', 'Frog', 'Horse', 'Ship', 'Truck'] 
for i in range(16):
    plt.subplot(4,4,i+1)
    plt.xticks([])
    plt.yticks([])
    plt.imshow(training_images[i], cmap= plt.cm.binary)
    plt.xlabel(class_name[training_labels[i][0]])

plt.show()

training_images = training_images[:20000]
training_labels = training_labels[:20000]
testing_images = testing_images[:4000]
testing_labels = testing_labels[:4000]

cnn = models.Sequential()
cnn.add(keras.layers.Conv2D(filters=32, kernel_size=3, padding='same', activation='relu',input_shape=(128,128,3)))
cnn.add(keras.layers.Conv2D(filters=32, kernel_size=3, activation='relu'))
cnn.add(keras.layers.MaxPool2D(pool_size=2,strides=2))

cnn.add(keras.layers.Conv2D(filters=64, kernel_size=3, padding='same', activation='relu'))
cnn.add(keras.layers.Conv2D(filters=64, kernel_size=3, activation='relu'))
cnn.add(keras.layers.MaxPool2D(pool_size=2,strides=2))

cnn.add(keras.layers.Conv2D(filters=128, kernel_size=3, padding='same', activation='relu'))
cnn.add(keras.layers.Conv2D(filters=128, kernel_size=3, activation='relu'))
cnn.add(keras.layers.MaxPool2D(pool_size=2,strides=2))

cnn.add(keras.layers.Conv2D(filters=256, kernel_size=3, padding='same', activation='relu'))
cnn.add(keras.layers.Conv2D(filters=256, kernel_size=3, activation='relu'))
cnn.add(keras.layers.MaxPool2D(pool_size=2,strides=2))

cnn.add(keras.layers.Conv2D(filters=512, kernel_size=3, padding='same', activation='relu'))
cnn.add(keras.layers.Conv2D(filters=512, kernel_size=3, activation='relu'))
cnn.add(keras.layers.MaxPool2D(pool_size=2,strides=2))

cnn.add(keras.layers.Dropout(0.25))
cnn.add(keras.layers.Flatten())
cnn.add(keras.layers.Dense(units=1500, activation='relu'))
cnn.add(keras.layers.Dropout(0.4))
cnn.add(keras.layers.Dense(units=38, activation='softmax'))

#compile the training phase
cnn.compile(optimizer=keras.optimizers.legacy.Adam(
   learning_rate=0.0001, loss='categorical_crossentropy', metrics=['accuracy'] ))
cnn.summary()