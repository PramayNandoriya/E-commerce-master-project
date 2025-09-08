import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from database import mysql

def get_user_item_matrix():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT user_id, product_id FROM user_activity WHERE action IN ('view','cart','purchase')")
    rows = cursor.fetchall()
    cursor.close()

    if not rows:
        return None

    df = pd.DataFrame(rows, columns=['user_id', 'product_id'])
    user_item_matrix = df.pivot_table(index='user_id', columns='product_id', aggfunc=len, fill_value=0)
    return user_item_matrix

def recommend_for_user(user_id, top_n=4):
    matrix = get_user_item_matrix()
    if matrix is None or user_id not in matrix.index:
        return []

    similarity = cosine_similarity(matrix)
    sim_df = pd.DataFrame(similarity, index=matrix.index, columns=matrix.index)

    similar_users = sim_df[user_id].sort_values(ascending=False)[1:6]
    recommendations = matrix.loc[similar_users.index].sum().sort_values(ascending=False)
    user_products = matrix.loc[user_id]
    recommendations = recommendations[user_products == 0]

    return list(recommendations.head(top_n).index)
