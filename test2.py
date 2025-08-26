import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import shapiro, skew, kurtosis, normaltest

# Đọc dữ liệu
df = pd.read_csv("user_summary.csv")

# Lấy cột cần phân tích
data = df["num_course_order"].dropna()

# Tính các chỉ số mô tả
desc = data.describe()
skewness = skew(data)
kurt = kurtosis(data)
shapiro_stat, shapiro_p = shapiro(data.sample(min(len(data), 5000)))  # Giới hạn mẫu nếu quá lớn
dagostino_stat, dagostino_p = normaltest(data)

# In kết quả
print("📊 Thống kê mô tả:")
print(desc)
print(f"\nSkewness (độ lệch): {skewness:.4f}")
print(f"Kurtosis (độ nhọn): {kurt:.4f}")
print(f"\nShapiro-Wilk test: p = {shapiro_p:.5f}")
print(f"D’Agostino test: p = {dagostino_p:.5f}")
if shapiro_p < 0.05 or dagostino_p < 0.05:
    print("❗ Dữ liệu KHÔNG phân phối chuẩn.")
else:
    print("✅ Dữ liệu có thể là phân phối chuẩn.")

# Vẽ histogram
plt.figure(figsize=(10,6))
sns.histplot(data, bins=30, kde=True, color='skyblue')
plt.title("Histogram: num_course_order")
plt.xlabel("Số khoá học đã đăng ký")
plt.ylabel("Số lượng người dùng")
plt.grid(True)
plt.show()
