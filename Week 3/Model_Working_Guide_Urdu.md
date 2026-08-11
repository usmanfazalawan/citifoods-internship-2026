# Complete Guide: House Price Prediction Model Kaise Bana
**AI & Computer Science Internship — Week 3**
**Online Citi Foods (Pvt) Limited**

Ye guide aapko step by step samjhayegi ke model kaise bana, kaise train hua, aur GUI app mein kya kya use hua hai — har cheez ki working aur maqsad ke sath.

---

## PART 1: Poora Process Ek Nazar Mein

Model banane ka kaam 3 alag phases mein hua hai:

1. **Dataset banana** — houses ka data (Area, Bedrooms, Price, etc.)
2. **Model train karna** — Jupyter Notebook mein Linear Regression algorithm use karke
3. **GUI App banana** — trained model ko ek simple form ke through use karne ke liye

Chalein har phase ko detail mein samajhte hain.

---

## PART 2: Dataset Kaise Bana

Humne 300 houses ka fake (synthetic) data generate kiya — kyun ke real dataset available nahi tha. Har house ke 5 features hain:

| Column | Kya hai |
|---|---|
| `Area_sqft` | Ghar ka area square feet mein |
| `Bedrooms` | Kamron ki tadaad |
| `Bathrooms` | Bathrooms ki tadaad |
| `Age_years` | Ghar kitne saal purana hai |
| `Location_Score` | Location ki quality (1-10) |
| `Price` | Ghar ki qeemat (ye woh cheez hai jo model predict karta hai) |

Price ko is formula se calculate kiya gaya (thora random noise ke sath, taake real data jaisa lage):

```
Price = (Area × 150) + (Bedrooms × 200,000) + (Bathrooms × 150,000)
        − (Age × 8,000) + (Location_Score × 100,000) + random noise
```

Iska matlab: zyada area, zyada bedrooms, achi location = zyada price. Zyada age = kam price. Ye bilkul waisi hi soch hai jaisi real estate mein hoti hai.

---

## PART 3: Model Train Karne Ka Poora Process (`House_Price_Prediction.ipynb`)

Ye asal "AI banane" wala kaam hai. Neeche har step explain hai:

### Step 1 — Libraries Import Karna
```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
```

- **pandas** — data ko table (DataFrame) ki shakal mein load aur manage karne ke liye. CSV file read karne ke liye `pd.read_csv()` isi se aata hai.
- **numpy** — numbers/arrays par mathematical operations ke liye (jaise square root nikalna).
- **matplotlib** — graphs aur charts banane ke liye (jaise Area vs Price ka scatter plot).
- **scikit-learn (sklearn)** — ye asal "Machine Learning" library hai. Isi se `LinearRegression` model aata hai, data split karne ka function aata hai, aur accuracy check karne wale functions aate hain.

### Step 2 — Dataset Load Karna
```python
df = pd.read_csv('house_prices.csv')
```
CSV file ko ek table (DataFrame) mein load kiya — jaise Excel sheet Python mein khul jati hai.

### Step 3 — Data Cleaning
```python
df['Bathrooms'] = df['Bathrooms'].fillna(df['Bathrooms'].median())
```
Dataset mein `Bathrooms` column ki 10 values jaan boojh kar khaali (missing) rakhi gayi thin — real world data mein aksar aisa hota hai. Humne unko us column ki **median** (beech ki value) se bhar diya, taake model crash na ho aur data distort bhi na ho.

**Q: Data cleaning kyun zaroori hai?** Agar model ko incomplete data doge, to wo error de ga ya galat seekhega. Isliye pehle data ko saaf karna zaroori hai.

### Step 4 — Features aur Label Alag Karna
```python
X = df[['Area_sqft', 'Bedrooms', 'Bathrooms', 'Age_years', 'Location_Score']]
y = df['Price']
```
- **X (Features)** — wo inputs jinse model seekhta hai (area, bedrooms, etc.)
- **y (Label)** — wo cheez jo model predict karna seekhta hai (Price)

Simple lafzon mein: X = sawalat, y = jawab. Model ko dono dikhaye jate hain training ke waqt taake wo pattern seekh sake.

### Step 5 — Train-Test Split
```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
```
Dataset ko 2 hisso mein baant diya:
- **80% data (Training set)** — model isse seekhta hai
- **20% data (Testing set)** — model ne ye data kabhi nahi dekha, isi se check karte hain ke model ne sach mein pattern seekha hai ya sirf ratta laga liya hai

**Analogy:** Ye aisa hai jaise ek student ko practice questions (80%) dekar padhaya jaye, phir exam mein naye questions (20%) diye jayein — taake pata chale student ne concept samjha hai ya sirf answers yaad kiye hain.

### Step 6 — Model Train Karna (Asal "AI" Wala Kaam)
```python
model = LinearRegression()
model.fit(X_train, y_train)
```
Ye sabse important line hai. `LinearRegression()` ek khaali model banata hai, aur `.fit()` function usko training data (`X_train`, `y_train`) dikha kar **train** karta hai.

**Andar kya ho raha hai (simple tareeke se):** Linear Regression har feature (Area, Bedrooms, etc.) ko ek number (coefficient/weight) deta hai, jo batata hai ke wo feature price par kitna asar dalta hai. Model training ke dauran in numbers ko baar baar adjust karta hai jab tak ke uske predictions actual prices ke jitna kareeb na ho jayein. Ye ek formula bana leta hai:

```
Price = (Area × coefficient1) + (Bedrooms × coefficient2) + ... + intercept
```

Ye coefficients training ke baad print kiye gaye the — wahi model ki "seekhi hui knowledge" hai.

### Step 7 — Predictions Banana aur Accuracy Check Karna
```python
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)
```
Model se test data (jo usne kabhi nahi dekha) par predictions mangwaye, phir compare kiya ke uski predictions actual prices se kitni close hain.

Aapke run mein: **R² = 0.8878**, matlab model ne 88.78% price variation samajh liya — ye ek acha result hai.

### Step 8 — Naye Ghar Ki Price Predict Karna
```python
new_house = pd.DataFrame({'Area_sqft': [2200], 'Bedrooms': [3], ...})
predicted_price = model.predict(new_house)[0]
```
Ab trained model ko koi bhi naya ghar do (jo dataset mein bilkul nahi tha), aur wo price predict kar dega. Yehi cheez GUI app mein use hoti hai.

---

## PART 4: Model Ko Save Karna (`train_model.py`)

Notebook mein model train hua, lekin har baar app kholte waqt dobara train karna waqt zaya karna hoga. Isliye ek chota script bana jo:

```python
import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

df = pd.read_csv("house_prices.csv")
df['Bathrooms'] = df['Bathrooms'].fillna(df['Bathrooms'].median())
X = df[['Area_sqft', 'Bedrooms', 'Bathrooms', 'Age_years', 'Location_Score']]
y = df['Price']

model = LinearRegression()
model.fit(X, y)

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
```

Ye bilkul wahi training process hai jo notebook mein tha (load → clean → train), bas ek farq: aakhir mein `pickle.dump()` se trained model ko `model.pkl` naam ki file mein **save** kar diya.

**pickle kya karta hai?** Python ke kisi bhi object (yahan trained model) ko ek file mein "freeze" kar deta hai, taake wo dobara load ho sake bina dobara train kiye. Jaise ek recipe pehle se pak ke fridge mein rakh do — jab chahiye, seedha nikal kar use kar lo, dobara pakane ki zaroorat nahi.

---

## PART 5: GUI App Ka Poora Code Samjhein (`house_price_app.py`)

Ab wo hissa jo aapne poocha — imports aur unka kaam.

### `import customtkinter as ctk`
Ye wo library hai jisse **poori GUI window banti hai** — buttons, text boxes, labels, sab kuch. Ye normal Python ke `tkinter` ka hi ek modern/stylish version hai (dark mode, rounded corners, achi typography ke sath). Isi se aapki app ka window, form fields, "Predict Price" button — sab kuch bana hai.

**Kyun use hui?** Kyun ke aap chahte the ke koi normal insaan (bina coding samjhe) sirf form bhar ke result dekh sake — code ya terminal na dikhe. `customtkinter` bilkul yehi karta hai — ek professional dikhne wali window.

### `import pandas as pd`
Yahan bhi pandas isi liye use hui jaise notebook mein — kyun ke model ko prediction ke liye data ek **DataFrame (table)** ki shakal mein chahiye hota hai, sirf plain numbers nahi. Jab user form mein Area=2200, Bedrooms=3 waghera bharta hai, code unko ek chhoti si table mein convert karta hai:
```python
house = pd.DataFrame({"Area_sqft": [area], "Bedrooms": [bedrooms], ...})
```
Phir yehi table model ko diya jata hai prediction ke liye — kyun ke model bilkul isi format par train hua tha.

### `import pickle`
Ye wahi library hai jisse `train_model.py` ne model ko `model.pkl` mein save kiya tha. GUI app mein isko **ulta kaam** ke liye use kiya:
```python
with open("model.pkl", "rb") as f:
    return pickle.load(f)
```
`pickle.load()` us saved file ko wapas ek asli, ready-to-use trained model mein badal deta hai — bina dobara training kiye. Isi wajah se app turant khulta hai aur prediction bhi turant deta hai.

### `import os`
Ye Python ki built-in library hai jo **operating system se baat karne** ke kaam aati hai — jaise files/folders check karna. Humne isko sirf ek jagah use kiya:
```python
if not os.path.exists("model.pkl"):
```
Ye check karta hai ke `model.pkl` file us folder mein maujood hai ya nahi, app khulte hi. Agar file nahi mili (yani aapne `train_model.py` nahi chalaya), to app crash hone ke bajaye ek friendly message dikhata hai: *"model.pkl not found. Run train_model.py first."*

---

## PART 6: App Ke Andar Har Function Ka Kaam

| Function | Kya karta hai |
|---|---|
| `__init__()` | App shuru hote hi window banata hai, sab fields/buttons rakhta hai, aur model ko load karta hai |
| `_add_field()` | Har form field (label + text box ka jora) banane ka helper — taake 5 baar wahi code na likhna pare |
| `load_model()` | `model.pkl` file check karta hai aur usko memory mein load karta hai |
| `predict_price()` | Button click (ya Enter key) hone par chalta hai — form se values leta hai, check karta hai ke sahi numbers hain, phir model se prediction leta hai aur result dikhata hai |
| `show_error()` | Agar model file na mile to error message dikhata hai |

---

## PART 7: Poori Cheez Ek Sentence Mein

> **Notebook mein humne data se ek pattern seekhne wala model banaya (training). `train_model.py` ne us seekhe hue pattern ko ek file mein save kiya (`model.pkl`). GUI app ne wo saved pattern load kiya aur ek simple form ke zariye kisi bhi normal insaan ko usse prediction lene diya — bina code dikhaye.**

---

## PART 8: Agar Koi Poochay "Ye Kaise Kaam Karta Hai" To Kya Boliye

1. **"Model kaise bana?"** → "Maine 300 houses ka data liya, usko clean kiya, 80% data se model ko train kiya (Linear Regression algorithm), aur baaki 20% data se check kiya ke model kitna sahi predict karta hai — 88.78% accuracy mili (R² score)."

2. **"Model train kaise hota hai?"** → "Model har feature (area, bedrooms, etc.) ko ek number/weight deta hai, aur training ke dauran in numbers ko adjust karta rehta hai jab tak predictions actual prices ke jitna kareeb na ho jayein."

3. **"GUI app kaise kaam karta hai?"** → "Model pehle se train ho kar ek file (`model.pkl`) mein save hai. App khulte hi wo file load hoti hai, user form bharta hai, aur wahi trained model us naye data par prediction deta hai — koi dobara training nahi hoti."

4. **"Kya ye 100% sahi hai?"** → "Nahi, koi bhi ML model 100% sahi nahi hota. Iska average error tقریبا Rs. 122,800 hai — jo ek reasonable accuracy hai is tarah ke simple model ke liye."
