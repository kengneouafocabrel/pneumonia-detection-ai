from keras.api.models import load_model, Sequential
from keras.api.layers import Conv2D, MaxPooling2D, Activation, Dropout, Flatten, Dense
from keras.src.legacy.preprocessing.image import ImageDataGenerator
from keras.api.preprocessing.image import img_to_array


from PIL import Image
import numpy as np
import os

img_width , img_height= 150, 150

trainRescale = ImageDataGenerator(rescale=1./255)

trainData = trainRescale.flow_from_directory(
    'TRAIN/',
    target_size=(img_width, img_height),
    color_mode='grayscale',
    batch_size = 32,
    class_mode = 'binary'
)

model = Sequential()

model.add(Conv2D(32, (3,3), input_shape = (img_width, img_height, 1)))
model.add(Activation('relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))

model.add(Conv2D(32, (3,3)))
model.add(Activation('relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))

model.add(Conv2D(64, (3,3)))
model.add(Activation('relu'))
model.add(MaxPooling2D(pool_size=(2, 2)))

model.add(Flatten())

model.add(Dense(64))
model.add(Activation('relu'))
model.add(Dropout(0.5))

model.add(Dense(1))
model.add(Activation('sigmoid'))

model.compile( loss = 'binary_crossentropy',
              optimizer= 'rmsprop',
              metrics= ['accuracy'])

model.fit(
    trainData,
    epochs = 50
)

# Save the model in the native Keras format
model.save('pneumonia_keras.keras')

# Save the model weights
model.save_weights('model_weights.weights.h5')

testImages = os.listdir('TEST/')

for image in testImages:
    img = Image.open('TEST/'+ image)
    img = img.resize((img_width, img_height), resample=Image.Resampling.LANCZOS) # add parentheses around the arguments
    img = img_to_array(img)
    img = np.expand_dims(img, axis = 0)
    img = img / 255.0
    result = model.predict(img)
    
    if result[0][0] >= 0.5:
        prediction = 'PNEUMONIA'
    else:
        prediction = 'NORMAL'
        
    print('the image' , image, 'is classified as', prediction)
        
    