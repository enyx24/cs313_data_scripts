import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

# Đọc dữ liệu từ file CSV
file_path = "user_summary.csv"
df = pd.read_csv(file_path)

# *Thay thế NaN bằng 0*
df.fillna(0, inplace=True)

# Tiền xử lý - chuẩn hóa các cột cần thiết cho phân cụm
features = ['num_course_order', 'num_comments', 'total_video_watched', 'avg_speed', 
            'total_watch_time', 'num_questions_answered', 'avg_score', 
            'num_attempts', 'correct_rate']

# Chuẩn hóa dữ liệu
scaler = StandardScaler()
scaled_data = scaler.fit_transform(df[features])

# *Elbow Method* để tìm số cụm tối ưu
inertia = []
K = range(1, 11)
for k in K:
    kmeans = KMeans(n_clusters=k, random_state=42)
    kmeans.fit(scaled_data)
    inertia.append(kmeans.inertia_)

# Chọn k = 3 theo Elbow Method
optimal_k = 3
kmeans = KMeans(n_clusters=optimal_k, random_state=42)
kmeans.fit(scaled_data)

# Lấy các nhãn và centroid từ KMeans
labels = kmeans.labels_
centroids = kmeans.cluster_centers_

# *PCA* để giảm chiều dữ liệu xuống còn 2 chiều
pca = PCA(n_components=2)
pca_components = pca.fit_transform(scaled_data)

# Vẽ scatter plot với PCA
plt.figure(figsize=(10, 7))
scatter = plt.scatter(pca_components[:, 0], pca_components[:, 1], c=labels, cmap='viridis', marker='o', edgecolor='k')

# Thêm nhãn vào các điểm trên biểu đồ
# for i in range(len(pca_components)):
#     plt.text(pca_components[i, 0], pca_components[i, 1], str(labels[i]), fontsize=9, color='black', ha='center')

# Vẽ các centroid (tâm cụm) trên biểu đồ
plt.scatter(centroids[:, 0], centroids[:, 1], s=300, c='red', marker='X', label='Centroids')

plt.title('PCA Scatter Plot of Students by Cluster')
plt.xlabel('PCA Component 1')
plt.ylabel('PCA Component 2')
plt.colorbar(label='Cluster')
plt.legend()


plt.show()