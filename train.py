import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.datasets import cifar10
from tensorflow.keras.utils import to_categorical

# Завантажуємо CIFAR-10 (10 класів: літаки, машини тощо)
(x_train, y_train), (x_test, y_test) = cifar10.load_data()

# Підготовка даних
x_train = x_train.astype('float32') / 255
x_test = x_test.astype('float32') / 255
y_train = to_categorical(y_train, 10)
y_test = to_categorical(y_test, 10)

# Архітектура CNN
model = models.Sequential([
    layers.Conv2D(32, (3,3), activation='relu', input_shape=(32,32,3)),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2,2)),
    layers.Conv2D(64, (3,3), activation='relu'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2,2)),
    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.BatchNormalization(),
    layers.Dense(10, activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Навчання
model.fit(x_train, y_train, epochs=10, batch_size=32, validation_data=(x_test, y_test))

# Оцінка
loss, acc = model.evaluate(x_test, y_test)
print(f'Точність: {acc*100:.2f}%')

# Збереження
model.save('cifar_model.keras')
print('Модель збережена як cifar_model.keras')