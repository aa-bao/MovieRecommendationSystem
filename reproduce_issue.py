
import pandas as pd
from surprise import Dataset, Reader, SVD
from surprise.model_selection import cross_validate

# Load data
print("Loading data...")
df = pd.read_csv('backend/data/train_data_no_fea_work.csv')
# Use a subset to be faster
df = df.head(10000) 

print("Data loaded.")

df_model = df[['userId', 'movieId', 'rating']].dropna()
df_model['userId'] = df_model['userId'].astype(str)
df_model['movieId'] = df_model['movieId'].astype(str)

# Reader
reader = Reader(rating_scale=(1, 5))
data = Dataset.load_from_df(df_model[['userId', 'movieId', 'rating']], reader)
trainset = data.build_full_trainset()

# Algorithm
algo = SVD(
    n_factors=150,
    n_epochs=50,
    lr_all=0.01,
    reg_all=0.05,
    random_state=123
)

print("Training...")
algo.fit(trainset)
print("Training done.")

# Test
test_user = df_model['userId'].iloc[0]
print(f"Testing for user {test_user}")
predictions = []
for mid in df_model['movieId'].unique()[:10]:
    pred = algo.predict(test_user, mid)
    predictions.append(pred.est)
    print(f"Movie {mid}: {pred.est}")

if all(p == 5.0 for p in predictions):
    print("ISSUE REPRODUCED: All predictions are 5.0")
else:
    print("Predictions look normal (varied).")
