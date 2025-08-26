import pandas as pd
import json
from collections import defaultdict

# Hàm load JSON line-by-line với báo lỗi
def load_jsonl_file(filepath):
    data = []
    errors = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError:
                errors.append(f"Lỗi JSON ở dòng {i} trong {filepath}")
    return data, errors

# Load các file
video_data, video_errors = load_jsonl_file("filtered_user_video.json")
comment_data, comment_errors = load_jsonl_file("filtered_comment.json")
user_data, user_errors = load_jsonl_file("user.json")
problems_df = pd.read_csv("filtered_user_problem.csv")
print("[DEBUG] Load xong các file JSON")

# Thay thế giá trị null trong 'score' bằng 'is_correct' nếu 'is_correct' không null
replaceable_rows = problems_df["score"].isnull() & problems_df["is_correct"].notnull()
problems_df.loc[replaceable_rows, "score"] = problems_df.loc[replaceable_rows, "is_correct"]

# Tập hợp lỗi nếu có
errors = video_errors + comment_errors + user_errors

# Load user IDs
user_ids_df = pd.read_csv("timely_users_ids.csv", usecols=["id"])
user_ids_set = set(user_ids_df["id"].astype(str))
print("[DEBUG] Tổng số user_id trong timely_users_ids.csv:", len(user_ids_set)) 

# Load course-comment mapping
comment_course_map = {}
with open("course-comment.txt", 'r', encoding='utf-8') as f:
    for line in f:
        course_id, comment_id = line.strip().split('\t')
        comment_course_map[comment_id] = course_id
print("[DEBUG] Tổng số dòng trong course-comment.txt:", len(comment_course_map))

# Load exercise-problem mapping
problem_to_exercise = {}
with open("exercise-problem.txt", 'r', encoding='utf-8') as f:
    for line in f:
        ex_id, problem_id = line.strip().split('\t')
        problem_to_exercise[problem_id] = ex_id
print("[DEBUG] Tổng số dòng trong exercise-problem.txt:", len(problem_to_exercise))

# Load resource-course mapping
resource_course_map = {}
with open("filtered_course_resource.json", 'r', encoding='utf-8') as f:
    for line in f:
        try:
            obj = json.loads(line)
            course_id = obj["course_id"]
            for res_id in obj.get("resource_ids", []):
                resource_course_map[res_id] = course_id
        except Exception as e:
            errors.append(f"Lỗi khi đọc dòng trong filtered_course_resource.json: {e}")
print("[DEBUG] Tổng số dòng trong filtered_course_resource.json:", len(resource_course_map))

# Khởi tạo dict lưu trữ kết quả theo (user_id, course_id)
def init_user_course_stats():
    return {
        "total_watch_time": 0.0,
        "total_segments": 0,
        "sum_speed": 0.0,
        "video_ids": set(),
        "num_comments": 0,
        "num_questions_answered": 0,
        "total_score": 0.0,
        "total_attempts": 0,
        "num_correct": 0
    }

user_course_stats = defaultdict(init_user_course_stats)

# ⚠️ Khởi tạo sẵn tất cả cặp (user_id, course_id) từ user.json
for user in user_data:
    uid = user.get("id")
    if not uid or uid not in user_ids_set:
        continue
    course_list = user.get("course_order", [])
    for raw_cid in course_list:
        course_id = f"C_{raw_cid}"
        key = (uid, course_id)
        _ = user_course_stats[key]  # tạo key

print("[DEBUG] Tổng số cặp (user_id, course_id) đã khởi tạo:", len(user_course_stats))

# 1. Video watching
for entry in video_data:
    uid = entry["user_id"]
    if uid not in user_ids_set:
        continue
    for video in entry.get("seq", []):
        vid = video.get("video_id")
        course_id = resource_course_map.get(vid)
        if not course_id:
            continue
        key = (uid, course_id)
        user_course_stats[key]["video_ids"].add(vid)
        for seg in video.get("segment", []):
            user_course_stats[key]["total_watch_time"] += seg["end_point"] - seg["start_point"]
            user_course_stats[key]["sum_speed"] += seg["speed"]
            user_course_stats[key]["total_segments"] += 1
print("[DEBUG] Xong video")

# 2. Comments
for comment in comment_data:
    uid = "U_" + str(comment["user_id"])
    if uid not in user_ids_set:
        continue
    cid = comment.get("comment_id")
    course_id = comment_course_map.get(cid)
    if not course_id:
        continue
    key = (uid, course_id)
    user_course_stats[key]["num_comments"] += 1
print("[DEBUG] Xong comment")

# 3. Problems (refactored)
missing_course = set()
missing_ex = set()
missing_user = 0

print("[CHECK] Số dòng null hiện tại:")
print(problems_df[["score", "attempts", "is_correct"]].isnull().sum())

for idx, row in problems_df.iterrows():
    uid = row["user_id"]
    if uid not in user_ids_set:
        missing_user += 1
        continue

    pid = row["problem_id"]
    ex_id = problem_to_exercise.get(str(pid))
    if not ex_id:
        missing_ex.add(ex_id)
        continue

    course_id = resource_course_map.get(ex_id)
    if not course_id:
        missing_course.add(course_id)
        continue

    if pd.isna(row["score"]) or pd.isna(row["attempts"]) or pd.isna(row["is_correct"]):
        print(f"[SKIP] Null tại dòng {idx}: score={row['score']}, attempts={row['attempts']}, is_correct={row['is_correct']}")
        continue

    key = (uid, course_id)

    try:
        score = float(row["score"])
        attempts = int(row["attempts"])
        is_correct = int(row["is_correct"])
    except Exception as e:
        print(f"[DEBUG] Lỗi khi ép kiểu row {idx}: {e}")
        continue

    user_course_stats[key]["num_questions_answered"] += 1
    user_course_stats[key]["total_score"] += score
    user_course_stats[key]["total_attempts"] += attempts
    user_course_stats[key]["num_correct"] += is_correct

# Ghi missing_course ra file
with open("missing_course.txt", "w", encoding="utf-8") as f:
    for course_id in missing_course:
        f.write(f"{course_id}\n")

# Ghi missing_ex ra file
with open("missing_ex.txt", "w", encoding="utf-8") as f:
    for ex_id in missing_ex:
        f.write(f"{ex_id}\n")
print("[DEBUG] Xong problems")

# Tổng hợp kết quả
final_rows = []
for (uid, course_id), stats in user_course_stats.items():
    avg_speed = stats["sum_speed"] / stats["total_segments"] if stats["total_segments"] > 0 else 0.0
    avg_score = stats["total_score"] / stats["num_questions_answered"] if stats["num_questions_answered"] > 0 else 0.0
    correct_rate = stats["num_correct"] / stats["num_questions_answered"] if stats["num_questions_answered"] > 0 else 0.0

    row = {
        "user_id": uid,
        "course_id": course_id,
        "total_video_watched": len(stats["video_ids"]),
        "total_watch_time": round(stats["total_watch_time"], 2),
        "avg_speed": round(avg_speed, 3),
        "num_comments": stats["num_comments"],
        "num_questions_answered": stats["num_questions_answered"],
        "avg_score": round(avg_score, 3),
        "num_attempts": stats["total_attempts"],
        "correct_rate": round(correct_rate, 3)
    }

    if row["num_questions_answered"] == 0 and row["total_video_watched"] == 0 and row["num_comments"] == 0:
        print(f"[DEBUG] Row toàn 0: {uid}, {course_id}")

    final_rows.append(row)

# Ghi file kết quả
df = pd.DataFrame(final_rows)
df.to_csv("data2.csv", index=False)

print(f"📊 Tổng số dòng (user_id, course_id): {len(df)}")
print("🔍 Một số dòng ví dụ:")
print(df.head(5))

# Ghi log lỗi nếu có
if errors:
    with open("log_errors.txt", "w", encoding="utf-8") as logf:
        for err in errors:
            logf.write(err + "\n")
    print("⚠️ Có lỗi khi đọc file, đã lưu vào log_errors.txt")
else:
    print("✅ Không có lỗi khi đọc các file JSON.")

print("✅ Đã lưu file data2.csv.")
