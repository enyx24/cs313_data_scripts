import pandas as pd
from collections import Counter

# Đọc file
df1 = pd.read_csv("data2.csv")
df2 = pd.read_csv("user_summary.csv")

# Tiền xử lý: bỏ C_0 trong df1
df1_filtered = df1[df1["course_id"] != "C_0"]

# Gom nhóm df1 theo user_id để tính toán
grouped = df1_filtered.groupby("user_id").agg({
    "num_comments": "sum",
    "num_questions_answered": "sum",
    "total_video_watched": "sum",
    "course_id": pd.Series.nunique  # Số lượng course không trùng
}).reset_index()

# Đổi tên cột cho khớp với df2
grouped = grouped.rename(columns={
    "user_id": "user_ids",
    "course_id": "num_course_order"
})

# Giữ lại các cột cần so sánh
columns_to_compare = ["user_ids", "num_comments", "num_questions_answered", "total_video_watched", "num_course_order"]
df1_summary = grouped[columns_to_compare]
df2_summary = df2[columns_to_compare]

# Nối theo user_ids
merged = pd.merge(df1_summary, df2_summary, on="user_ids", suffixes=('_df1', '_df2'))

# Hàm kiểm tra khác biệt theo từng user
def compare_row(row):
    diffs = []
    for col in ["num_comments", "num_questions_answered", "total_video_watched", "num_course_order"]:
        if row[f"{col}_df1"] != row[f"{col}_df2"]:
            diffs.append(col)
    return diffs

# Áp dụng
merged["diff_columns"] = merged.apply(compare_row, axis=1)

# Thống kê
column_diff_count = Counter()
multi_diff_count = 0

for diff_list in merged["diff_columns"]:
    if len(diff_list) == 1:
        column_diff_count[diff_list[0]] += 1
    elif len(diff_list) >= 2:
        multi_diff_count += 1

# In kết quả
print("📊 Thống kê số lượng user bị lệch theo từng cột:")
for col in ["num_comments", "num_questions_answered", "total_video_watched", "num_course_order"]:
    print(f"- {col}: {column_diff_count[col]} user")

print(f"\n👥 Số user bị lệch từ 2 cột trở lên: {multi_diff_count}")
