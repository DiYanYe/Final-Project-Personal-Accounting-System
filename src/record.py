import csv
from typing import List, Optional


class Record:
    """封装对单个 CSV 记录文件的读写与统计操作。

    每条记录假设为列表格式，列顺序与原代码一致：
    [date, category, sign, amount, note]
    """

    def __init__(self, file_path: str):
        self.file_path = file_path

    def load_records(self) -> List[List[str]]:
        records: List[List[str]] = []
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                for row in reader:
                    if row:
                        records.append(row)
        except FileNotFoundError:
            pass
        return records

    def save_records(self, records: List[List[str]]) -> None:
        with open(self.file_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(records)

    def add_record(self, record: List[str]) -> None:
        with open(self.file_path, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(record)

    def delete_record(self, record_index: int) -> None:
        records = self.load_records()
        if 0 <= record_index < len(records):
            del records[record_index]
            self.save_records(records)

