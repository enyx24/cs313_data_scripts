import json

input_file = "course.json"  # thay bằng tên file gốc của bạn
output_file = "filtered_course_resource.json"

with open(input_file, "r", encoding="utf-8") as fin, open(output_file, "w", encoding="utf-8") as fout:
    for line in fin:
        try:
            data = json.loads(line)
            course_id = data.get("id")
            resource_ids = [res["resource_id"] for res in data.get("resource", [])]
            filtered = {
                "course_id": course_id,
                "resource_ids": resource_ids
            }

            fout.write(json.dumps(filtered, ensure_ascii=False) + "\n")
        except json.JSONDecodeError:
            print("⚠️ Lỗi khi đọc dòng JSON, dòng bị bỏ qua.")
