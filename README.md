# LAB 19 – Synthetic Dataset: Grid Navigation

## Ý tưởng và environment

Task: đưa agent từ `S` đến `G` trên lưới 7×7, 10×10 hoặc 15×15, tránh vật cản `#`, với bốn hành động `U/D/L/R`. Mỗi seed sinh một map có lời giải. BFS chỉ kiểm tra map khả thi và đặt giới hạn bước bằng đường ngắn nhất cộng số bước dư theo độ khó. Environment có `reset` và `step`. Task phù hợp với game AI và tạo dữ liệu đường đi có thể kiểm chứng tự động.

## Verifier và kiểm thử

`grid_env.verify` replay toàn bộ chuỗi hành động từ `S`, trả PASS nếu kết thúc tại `G` trong giới hạn. FAIL kèm lý do nếu hành động sai, ra ngoài map, đụng vật cản, quá giới hạn hoặc chưa tới đích. Không tin kết quả do model tự khai báo.

Đã thử 9 input sai trên map kiểm thử `S.G / .#. / ...`, giới hạn 4 bước: `PASS`, object tự khai báo PASS, chuỗi rỗng, `R`, `URR`, `DRUR`, `RRLRR`, `RRL`, `RRD`. Tất cả đều FAIL đúng lý do; `RR` PASS. Ví dụ `RRL` đã từng đến đích nhưng rời đi, verifier vẫn FAIL vì kiểm tra vị trí cuối. Bốn nhóm unit test đều chạy thành công (`python -m unittest -v`).

## Sinh, chấm và lọc

- Baseline offline: mô hình quyết định xác suất thủ công dùng khoảng cách Manhattan và số lần ghé ô; không dùng LLM hay BFS để chọn hành động. 30 task (seed 19–48), 5 lượt/task, RNG seed `task_seed*1000+trial`.
- ChatGPT: nhận trực tiếp map, giới hạn bước và yêu cầu trả chuỗi U/D/L/R. Hai lượt/map trong cùng phiên hội thoại: 10 map chuẩn (seed 19–28) và 6 map khó (seed 101–106). Câu trả lời lưu tại `dataset/chatgpt_candidates.jsonl` và `dataset/chatgpt_hard_candidates.jsonl`, không gọi API hay sửa đáp án sau khi chấm.
- Thử nghiệm độ khó: baseline chạy thêm 6 map/mức (seed 101–106), 5 lượt/map. Map trung bình là 10×10, xác suất vật cản 30%, đường ngắn nhất 14–25 bước, dư 2 bước. Map khó là 15×15, xác suất vật cản 35%, đường ngắn nhất 26–50 bước, không dư bước.

| Nguồn | Sinh | Giữ | Loại | Pass rate | Task có cả PASS/FAIL | Đường đi hợp lệ duy nhất theo task |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 150 | 90 | 60 | 60% | 21/30 | 76 |
| ChatGPT (chuẩn) | 20 | 20 | 0 | 100% | 0/10 | 17 |
| Baseline (trung bình) | 30 | 0 | 30 | 0% | 0/6 | 0 |
| Baseline (khó) | 30 | 0 | 30 | 0% | 0/6 | 0 |
| ChatGPT (khó) | 12 | 12 | 0 | 100% | 0/6 | 11 |
| **Tổng** | **242** | **122** | **120** | **50,4%** | — | — |

120 mẫu baseline bị loại do `goal_not_reached`: agent hết giới hạn bước trước khi đến đích. Tất cả mẫu được giữ trong `accepted.jsonl` và mẫu bị loại trong `rejected.jsonl` tương ứng. Mỗi dòng chứa seed, lưới, giới hạn, trial, câu trả lời, độ khó, nguồn và kết quả. Các mẫu lặp vẫn được giữ để đo pass rate theo lượt.

## Chạy lại (Python 3.10+, thư viện chuẩn)

```sh
python -m unittest -v
python generate.py
python generate.py --candidates dataset/chatgpt_candidates.jsonl --output dataset/chatgpt
python generate.py --difficulty medium --seed 101 --tasks 6 --trials 5 --output dataset/medium_baseline
python generate.py --difficulty hard --seed 101 --tasks 6 --trials 5 --output dataset/hard_baseline
python generate.py --difficulty hard --candidates dataset/chatgpt_hard_candidates.jsonl --output dataset/chatgpt_hard
```

Mỗi `summary.json` được tính trực tiếp từ các mẫu. Các lệnh có `--candidates` chấm lại câu trả lời ChatGPT đã lưu; để sinh mới, đưa các map từ `make_task(seed, difficulty)` cùng giới hạn tới model với yêu cầu trả duy nhất chuỗi U/D/L/R, rồi ghi JSONL gồm `seed`, `trial`, `answer`.

## Nhận xét

ChatGPT đạt 100% cả trên map chuẩn và map khó 15×15 với giới hạn đường đi ngắn nhất (26–29 bước ở 6 map thử). Baseline đạt 60% trên map chuẩn nhưng 0% ở hai mức cao hơn, cho thấy heuristic dễ mắc kẹt khi cần đi vòng xa đích. Phạm vi đánh giá là map tĩnh và hai lượt ChatGPT trong cùng phiên; chưa đo tổng quát hóa trên tập độc lập hay hiệu quả sau huấn luyện.

AI usage: ChatGPT hỗ trợ viết code, kiểm thử, sinh 32 chuỗi hành động và soạn báo cáo.
