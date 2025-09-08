# backend/models/recommendation.py
import os
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import json

def load_products(json_path=None):
    if json_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))  # backend/models/
        json_path = os.path.join(base_dir, "..", "products.json")

    with open(json_path, "r") as f:
        products = json.load(f)

    return pd.DataFrame(products)

def preprocess_data(df):
    df["price"] = df["price"].astype(float)
    df["brand_code"] = df["brand"].astype("category").cat.codes
    df["category_code"] = df["category"].astype("category").cat.codes
    return df

def cluster_products(df, n_clusters=3):
    features = df[["price", "brand_code", "category_code"]]
    X_scaled = StandardScaler().fit_transform(features)
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    df["cluster"] = kmeans.fit_predict(X_scaled)
    return df

def get_clustered_products():
    df = load_products()
    df = preprocess_data(df)
    df = cluster_products(df)

    # Rename for frontend consistency
    if "imageUrl" in df.columns:
        df.rename(columns={"imageUrl": "image_url"}, inplace=True)

    # Return only relevant fields
    fields_to_return = ["name", "brand", "price", "image_url", "category", "cluster"]
    return df[fields_to_return].to_dict(orient="records")
