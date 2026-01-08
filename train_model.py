import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

print("⏳ Training model...")
# 1. Create dummy data (Normal transactions mixed with high-value anomalies)
data = {'amount': [10, 20, 15, 10, 50, 12] * 100 }
df = pd.DataFrame(data)

# 2. Train Model
model = IsolationForest(contamination=0.01)
model.fit(df[['amount']])

# 3. Save
joblib.dump(model, 'fraud_model.pkl')
print("✅ Model trained and saved as 'fraud_model.pkl'")