# Team – LAB 19

- Tên nhóm: OneManArmySweep
- Lớp: L3B
- Nơi nộp: https://github.com/B1rdal/K5-L3B-Track3-DAY19-OneManArmySweep-SyntheticDatasetLab
- Task: Grid Navigation Synthetic Dataset

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
| 1 | ĐÀO ĐỨC SƠN | 2A202604105 | Environment, verifier, dataset và README |

## DaoDucSon-2A202604105

### Phần việc phụ trách

Phần 1 và 2: `grid_env.py`, `test_grid.py`, `generate.py`, `dataset/`, `README.md`.

### Đóng góp cụ thể

Environment sinh map có lời giải, agent gửi chuỗi U/D/L/R; verifier replay từng bước và kiểm tra vị trí cuối, vật cản, biên map và giới hạn bước. Đã thử 9 input sai, tất cả bị từ chối đúng lý do. Baseline sinh 210 mẫu trên ba mức độ khó, giữ 90, loại 120 vì chưa tới đích; ChatGPT sinh 32 mẫu trên map chuẩn và khó, giữ cả 32. ChatGPT hỗ trợ triển khai code, sinh chuỗi hành động, kiểm thử và báo cáo.

### Bằng chứng

- `python -m unittest -v`: 4 nhóm kiểm thử PASS.
- `python generate.py`: tái tạo 150 mẫu baseline (90 PASS, 60 FAIL).
- `python generate.py --candidates dataset/chatgpt_candidates.jsonl --output dataset/chatgpt`: chấm lại 20 mẫu ChatGPT (20 PASS).
- `python generate.py --difficulty medium --seed 101 --tasks 6 --trials 5 --output dataset/medium_baseline`: 30 FAIL.
- `python generate.py --difficulty hard --seed 101 --tasks 6 --trials 5 --output dataset/hard_baseline`: 30 FAIL.
- `python generate.py --difficulty hard --candidates dataset/chatgpt_hard_candidates.jsonl --output dataset/chatgpt_hard`: 12 PASS.
- Kết quả chi tiết: `dataset/summary.json`, `dataset/chatgpt/summary.json`, các file JSONL.
