# AI Fundamentals & Machine Learning — Study Notes
**AI & Computer Science Internship — Week 3**
**Online Citi Foods (Pvt) Limited**

---

## Part A: AI Fundamentals

### 1. Artificial Intelligence (AI)
The broad field of building systems that perform tasks normally requiring human intelligence — reasoning, perception, decision-making, and language understanding.

### 2. Machine Learning (ML)
A subset of AI where systems learn patterns from data rather than being explicitly programmed with rules. The model improves its performance as it sees more examples.

### 3. Deep Learning (DL)
A subset of ML using multi-layered neural networks, especially effective for unstructured data like images, audio, and text.

### 4. Natural Language Processing (NLP)
The branch of AI focused on enabling machines to understand, interpret, and generate human language — used in chatbots, translation, and sentiment analysis.

### 5. Computer Vision (CV)
Enables machines to interpret and process visual information from images and video — used in face recognition, object detection, and medical imaging.

### 6. Generative AI & LLMs
Models (like GPT-class Large Language Models) that generate new content — text, images, code — rather than only classifying or predicting existing categories.

### 7. AI Ethics
The study of responsible AI development: fairness, bias mitigation, transparency, privacy, accountability, and avoiding harm — especially important as AI systems increasingly influence hiring, lending, healthcare, and law enforcement decisions.

---

## Part B: AI Use-Cases Discussion (Practical)

A look at where AI concretely applies across industries, including this internship's own domain — food & grocery delivery.

| Industry | Use Case | AI Technique Involved |
|---|---|---|
| Food & Grocery Delivery (Citi Foods) | Delivery time estimation | Regression (ML) |
| Food & Grocery Delivery | Personalized product recommendations | Recommendation systems / ML |
| Food & Grocery Delivery | Demand forecasting for inventory | Time-series ML models |
| Food & Grocery Delivery | Customer support chatbot | NLP / LLMs |
| Retail / E-commerce | Fraud detection on transactions | Classification (ML) |
| Healthcare | Diagnosing disease from medical scans | Computer Vision / Deep Learning |
| Finance | Credit scoring & loan approval | Classification (ML) |
| Agriculture | Crop yield prediction | Regression (ML) |
| Transportation | Self-driving vehicle perception | Computer Vision / Deep Learning |
| Customer Service | Support chatbots & virtual assistants | NLP / Generative AI |

### Reflection: AI Applied to Citi Foods
Online Citi Foods, as a food & grocery delivery service, sits on a natural fit for several AI applications:
- **ETA prediction** for deliveries (a regression problem — similar in structure to this week's House Price Prediction task, just swapping "price" for "delivery time").
- **Demand forecasting** to reduce food waste and stock out-of-season items appropriately.
- **Personalized recommendations** based on order history to increase repeat orders.
- **Chatbot support** for order tracking and FAQs, reducing support team load.

### AI Ethics Considerations for This Domain
- **Bias**: A delivery-time or credit-scoring model trained on historical data can inherit biases (e.g. systematically slower service predictions for certain neighborhoods).
- **Transparency**: Customers should understand why a recommendation or a price/fee was generated.
- **Data Privacy**: Location and order-history data used for personalization must be handled securely and only with consent.

---

## Part C: Machine Learning — Core Concepts

### Dataset, Features & Labels
- **Dataset**: the full collection of records used to train and evaluate a model.
- **Features (X)**: the input variables the model learns from (e.g. area, bedrooms).
- **Label (y)**: the value the model is trying to predict (e.g. price).

### Training vs Testing Data
- The dataset is split (commonly 80/20) into a **training set**, used to fit the model, and a **testing set**, held back to evaluate how well the model generalizes to unseen data.
- Evaluating only on training data risks **overfitting** — a model that memorizes rather than learns.

### Data Cleaning & Model Accuracy
- Real-world data often has missing values, outliers, or inconsistent formatting — this must be cleaned before training (see the `Bathrooms` column handling in the House Price Prediction notebook).
- Model accuracy is measured differently for regression vs classification:
  - **Regression**: MAE, RMSE, R² (see House Price Prediction notebook)
  - **Classification**: Accuracy, Precision, Recall, F1-score, Confusion Matrix (see ML Algorithms Practice notebook)

---

## Part D: Algorithms Covered This Week

| Algorithm | Type | What it does |
|---|---|---|
| Linear Regression | Regression | Fits a straight-line relationship between features and a continuous target |
| Logistic Regression | Classification | Predicts probability of a binary outcome using a logistic (sigmoid) function |
| Decision Tree | Classification/Regression | Splits data through a series of if/else feature-based rules |
| KNN (K-Nearest Neighbors) | Classification/Regression | Classifies a point based on the majority label among its 'k' closest neighbors |

**Practical work covering these algorithms:**
- `House_Price_Prediction.ipynb` — Linear Regression (full ML workflow: cleaning, split, train, evaluate, predict)
- `ML_Algorithms_Practice.ipynb` — Logistic Regression, Decision Tree, KNN (loan approval classification, with model comparison)

**Tools used:** Python, Jupyter Notebook, Pandas, NumPy, Matplotlib, Scikit-learn
