"""Data processing module for analytics - needs refactoring."""


def process_data(data, filter_value, sort_by):
    result = []
    for item in data:
        if item["value"] > filter_value:
            result.append(item)
    result.sort(key=lambda x: x[sort_by])
    return result


def calculate_stats(numbers):
    total = 0
    for n in numbers:
        total = total + n
    count = len(numbers)
    avg = total / count
    max_val = numbers[0]
    min_val = numbers[0]
    for n in numbers:
        if n > max_val:
            max_val = n
        if n < min_val:
            min_val = n
    return {"total": total, "avg": avg, "max": max_val, "min": min_val, "count": count}


def export_csv(data, filename):
    f = open(filename, "w")
    f.write("id,name,value\n")
    for row in data:
        f.write(f"{row['id']},{row['name']},{row['value']}\n")
    f.close()


def import_csv(filename):
    f = open(filename, "r")
    lines = f.readlines()
    f.close()
    data = []
    for i in range(1, len(lines)):
        parts = lines[i].strip().split(",")
        data.append({"id": int(parts[0]), "name": parts[1], "value": float(parts[2])})
    return data


def transform_data(raw_data, multiplier):
    output = []
    for item in raw_data:
        new_item = {}
        new_item["id"] = item["id"]
        new_item["processed_value"] = item["value"] * multiplier
        new_item["timestamp"] = item.get("timestamp", "")
        output.append(new_item)
    return output


class DataHandler:
    def __init__(self):
        self.data = []

    def load(self, raw):
        self.data = raw
        return len(self.data)

    def filter(self, field, threshold):
        filtered = []
        for d in self.data:
            if d.get(field, 0) > threshold:
                filtered.append(d)
        self.data = filtered
        return len(self.data)

    def aggregate(self, field):
        total = 0
        for d in self.data:
            total = total + d.get(field, 0)
        return total / len(self.data) if self.data else 0
