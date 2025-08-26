import json
from datetime import datetime, timedelta

def check_quality(file_path):
    required_fields = ['id', 'user_id', 'resource_id', 'create_time']
    current_time = datetime.now()
    time_threshold = current_time - timedelta(days=5*365+8+30*3)  # 7 năm gần đây

    results = {
        'total': 0,
        'complete': 0,
        'consistent': 0,
        'timely': 0,
    }

    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue  # Bỏ qua dòng lỗi

            results['total'] += 1

            # Check completeness
            is_complete = all(field in entry and entry[field] is not None for field in required_fields)
            if is_complete:
                results['complete'] += 1

            # Check consistency
            is_consistent = True
            if not entry.get('id', '').startswith('Cm_'):
                is_consistent = False
            try:
                dt = datetime.strptime(entry.get('create_time', ''), "%Y-%m-%d %H:%M:%S")
            except ValueError:
                is_consistent = False

            if is_consistent:
                results['consistent'] += 1

            # Check timeliness
            try:
                create_dt = datetime.strptime(entry['create_time'], "%Y-%m-%d %H:%M:%S")
                if create_dt >= time_threshold:
                    results['timely'] += 1
            except:
                pass  # skip if invalid datetime

    # Tính tỉ lệ phần trăm
    for key in ['complete', 'consistent', 'timely']:
        ratio = (results[key] / results['total']) * 100 if results['total'] > 0 else 0
        print(f"{key.capitalize()} rate: {results[key]}/{results['total']} ({ratio:.2f}%)")

# Gọi hàm với file của bạn
check_quality('filtered_comment.json')
