import numpy as np
from itertools import product

# ==============================================
# 1. Варіант з НАВЧАННЯМ (3-3-1)
# ==============================================
np.random.seed(42)

# Генеруємо всі комбінації
X = np.array(list(product([0, 1], repeat=3)))

# Правило: рекомендуємо, якщо сума >= 2
y_true = np.array(X.sum(axis=1) >= 2).astype(float)

y_true = y_true.reshape(-1, 1)

print("Вхідні дані     → Рекомендація")
print("-" * 30)
for row, res in zip(X, y_true):
    print(f"{row} → {res.astype(int)}")

# X = np.array([[0,0,0],[0,0,1],[0,1,0],[0,1,1],[1,0,0],[1,0,1],[1,1,0],[1,1,1]])
# # Правильна логіка: 1 тільки якщо >= 2 параметри = 1
# y_true = np.array([[0,0,0,1,0,1,1,1]]).T

# Мережа 3-3-1
W1 = np.random.uniform(-2, 2, (3, 3))
b1 = np.random.uniform(-1, 1, (1, 3))
W2 = np.random.uniform(-2, 2, (3, 1))
b2 = np.random.uniform(-1, 1, (1, 1))

def sigmoid(x): return 1 / (1 + np.exp(-np.clip(x, -250, 250)))
def deriv(x): return x * (1 - x)

for epoch in range(10000):
    h = sigmoid(X @ W1 + b1)
    y_pred = sigmoid(h @ W2 + b2)
    error = y_true - y_pred
    d_out = error * deriv(y_pred)
    error_h = d_out @ W2.T
    d_h = error_h * deriv(h)
    W2 += h.T @ d_out * 0.5
    b2 += np.sum(d_out, axis=0, keepdims=True) * 0.5
    W1 += X.T @ d_h * 0.5
    b1 += np.sum(d_h, axis=0, keepdims=True) * 0.5

# Прогнози після навчання
h = sigmoid(X @ W1 + b1)
y_learned = sigmoid(h @ W2 + b2)
pred_learned = (y_learned > 0.5).astype(int)

# ==============================================
# 2. Варіант з РУЧНИМИ ВАГАМИ (3-3-1) 
# ==============================================
def recommend_handcrafted(price, area, location):
    x = np.array([price, area, location])
    
    # 3 нейрони прихованого шару — кожен перевіряє свою пару
    pairs = np.array([
        [1.0, 1.0, 0.0],  # ціна + площа
        [1.0, 0.0, 1.0],  # ціна + район
        [0.0, 1.0, 1.0]   # площа + район
    ])
    
    hidden = (x @ pairs.T >= 2).astype(int)  # кожен нейрон =1, якщо обидва параметри =1
    result = 1 if np.sum(hidden) >= 1 else 0   # OR між парами
    return result, hidden

# ==============================================
# КРАСИВА ТАБЛИЦЯ ПОРІВНЯННЯ
# ==============================================
print("="*80)
print("               ПОРІВНЯННЯ ДВОХ МОДЕЛЕЙ ПІДБОРУ ЖИТЛА")
print("="*80)
print("Ціна Площа Район │ Очікуваний │ Навчена мережа │ Ручні ваги │ Хто правий?")
print("                 │ результат  │ (ймовірність)  │ (результат)│")
print("-"*80)

for i in range(8):
    x = X[i]
    true = y_true[i][0].astype(int)
    prob_learned = y_learned[i][0]
    pred_l = pred_learned[i][0]
    
    hand_result, _ = recommend_handcrafted(*x)
    
    status_learned = "OK" if pred_l == true else "ПОМИЛКА"
    status_hand = "OK" if hand_result == true else "ПОМИЛКА"
    
    winner = "Ручні ваги" if status_hand == "OK" and status_learned != "OK" else \
             "Навчена" if status_learned == "OK" and status_hand != "OK" else \
             "Обидві" if status_hand == "OK" and status_learned == "OK" else "Ніхто"
    
    print(f"{x[0]:^4} {x[1]:^5} {x[2]:^5} │     {true}      │  {pred_l} ({prob_learned:6.4f}) {status_learned:>8} │"
          f"     {hand_result}      {status_hand:>8} │ {winner}")

print("-"*80)
accuracy_learned = np.mean(pred_learned == y_true) * 100
accuracy_hand = np.mean([recommend_handcrafted(*X[i])[0] == y_true[i][0] for i in range(8)]) * 100
print(f"Точність навченої мережі : {accuracy_learned:5.1f}%")
print(f"Точність ручних ваг      : {accuracy_hand:5.1f}%")
