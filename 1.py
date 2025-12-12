import numpy as np

np.random.seed(1)

# Функція активації sigmoid
def sigmoid(x):
    return 1 / (1 + np.exp(-x))

# Похідна sigmoid
def sigmoid_deriv(x):
    return x * (1 - x)

# Вхідні дані
inputs = np.array([
    [0,0,0,0], [0,0,0,1], [0,0,1,0], [0,0,1,1],
    [0,1,0,0], [0,1,0,1], [0,1,1,0], [0,1,1,1],
    [1,0,0,0], [1,0,0,1], [1,0,1,0], [1,0,1,1],
    [1,1,0,0], [1,1,0,1], [1,1,1,0], [1,1,1,1]
])

# Цільові значення
targets = np.array([[0,0,0,1,0,1,0,1,1,1,1,1,1,1,1,1]]).T

# Ініціалізація ваг
w_hidden = np.random.uniform(-1,1,(4,2))
b_hidden = np.random.uniform(-1,1,(1,2))
w_output = np.random.uniform(-1,1,(2,1))
b_output = np.random.uniform(-1,1,(1,1))

lr = 0.1  # Швидкість навчання
epochs = 10000  # Кількість епох

for epoch in range(epochs):
    # Пряме поширення
    hidden_in = np.dot(inputs, w_hidden) + b_hidden
    hidden_out = sigmoid(hidden_in)
    output_in = np.dot(hidden_out, w_output) + b_output
    output_out = sigmoid(output_in)
    
    # Помилка та дельти
    output_err = targets - output_out
    output_delta = output_err * sigmoid_deriv(output_out)
    hidden_err = np.dot(output_delta, w_output.T)
    hidden_delta = hidden_err * sigmoid_deriv(hidden_out)
    
    # Оновлення ваг
    w_output += lr * np.dot(hidden_out.T, output_delta)
    b_output += lr * np.sum(output_delta, axis=0)
    w_hidden += lr * np.dot(inputs.T, hidden_delta)
    b_hidden += lr * np.sum(hidden_delta, axis=0)
    
    if epoch % 1000 == 0:
        loss = np.mean(np.abs(output_err))
        print(f'Epoch {epoch}, Loss: {loss:.4f}')

# Вивід вагових коефіцієнтів після навчання
print("\nВаги прихованого шару:\n", w_hidden)
print("Зсуви прихованого шару:\n", b_hidden)
print("Ваги вихідного шару:\n", w_output)
print("Зсув вихідного шару:\n", b_output)

print("\n" + "="*55)
print("ТЕСТУВАННЯ НА ВСІХ 16 КОМБІНАЦІЯХ")
print("="*55)

# Пряме поширення для тестування
hidden_layer_input = np.dot(inputs, w_hidden) + b_hidden
hidden_layer_output = sigmoid(hidden_layer_input)
output_layer_input = np.dot(hidden_layer_output, w_output) + b_output
predictions = sigmoid(output_layer_input)

# Округлення до 0 або 1
predicted_classes = (predictions > 0.5).astype(int)

print("X1 X2 X3 X4 → Реальний Y | Прогноз (ймовірність) | Клас")
print("-" * 55)
for i in range(16):
    x = inputs[i]
    real = targets[i][0]
    prob = predictions[i][0]
    pred = predicted_classes[i][0]
    correct = "OK" if pred == real else "ПОМИЛКА!"
    print(f"{x[0]}  {x[1]}  {x[2]}  {x[3]}  →    {real}     |   {prob:.4f}   →   {pred}    {correct}")

accuracy = np.mean(predicted_classes == targets) * 100
print(f"\nТочність класифікації: {accuracy:.2f}%")