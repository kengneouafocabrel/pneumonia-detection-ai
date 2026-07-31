import os
os.environ['TF_USE_LEGACY_KERAS'] = 'True'
import tensorflow as tf
import tf_keras
import pandas as pd
import keras
import matplotlib.pyplot as plt
from keras.models import load_model, Sequential
from keras.layers import Conv2D, MaxPool2D, Activation, Dropout, Flatten, Dense
from keras.src.legacy.preprocessing.image import ImageDataGenerator
from keras.preprocessing.image import img_to_array

from PIL import Image
import numpy as np


from keras.utils import image_dataset_from_directory

import seaborn as sns

training_set = image_dataset_from_directory(
'TRAIN',
labels="inferred",
label_mode = "categorical",
color_mode= "grayscale",
class_names=  ['NORMAL', 'PNEUMONIA'],
batch_size= 32,
image_size = (128, 128),
shuffle = True,
seed = None,
validation_split = None,
subset= None,
interpolation = "bilinear",
follow_links = False,
crop_to_aspect_ratio= False
)

#build our model 

cnn = keras.models.Sequential()
cnn.add(keras.layers.Conv2D(filters=32, kernel_size=3, padding='same', activation='relu',input_shape=(128,128,1)))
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
cnn.add(Dense(units=2, activation='softmax'))

#compile the training phase
optimizer = tf_keras.optimizers.Adam(learning_rate=0.0001)
cnn.compile(optimizer='rmsprop', loss='categorical_crossentropy', metrics=['accuracy'])
cnn.summary()

cnn.fit(
    training_set,
    epochs = 128
)

# Save the model in the native Keras format
cnn.save('model_keras.keras')

# Save the model weights
cnn.save_weights('model_weights.weights.h5')

testImages = os.listdir('TEST/')

for image in testImages:
    img = Image.open('TEST/'+ image)
    img = img.resize((128, 128), resample=Image.Resampling.LANCZOS) # add parentheses around the arguments
    img = img_to_array(img)
    img = np.expand_dims(img, axis = 0)
    img = img / 255.0
    result = cnn.predict(img)
    
    if result[0][0] >= 0.5:
        prediction = 'PNEUMONIA'
    else:
        prediction = 'NORMAL'
        
    print('the image' , image, 'is classified as', prediction)
        

