# LAB 19 – Synthetic Dataset: Grid Navigation

## Ý tưởng và environment

Task: đưa agent từ `S` đến `G` trên lưới 7×7, tránh vật cản `#`, với bốn hành động `U/D/L/R`. Mỗi seed sinh một map có lời giải. BFS chỉ kiểm tra map khả thi và đặt giới hạn bước bằng đường ngắn nhất + 2. Environment có `reset` và `step`. Task phù hợp với game AI và tạo dữ liệu đường đi có thể kiểm chứng tự động.

## Verifier và kiểm thử

`grid_env.verify` replay toàn bộ chuỗi hành động từ `S`, trả PASS nếu kết thúc tại `G` trong giới hạn. FAIL kèm lý do nếu hành động sai, ra ngoài map, đụng vật cản, quá giới hạn hoặc chưa tới đích. Không tin kết quả do model tự khai báo.

Đã thử 9 input sai trên map kiểm thử `S.G / .#. / ...`, giới hạn 4 bước: `PASS`, object tự khai báo PASS, chuỗi rỗng, `R`, `URR`, `DRUR`, `RRLRR`, `RRL`, `RRD`. Tất cả đều FAIL đúng lý do; `RR` PASS. Ví dụ `RRL` đã từng đến đích nhưng rời đi, verifier vẫn FAIL vì kiểm tra vị trí cuối. Ba nhóm unit test đều chạy thành công (`python -m unittest -v`).

## Sinh, chấm và lọc

- Baseline offline: mô hình quyết định xác suất thủ công dùng khoảng cách Manhattan và số lần ghé ô; không dùng LLM hay BFS để chọn hành động. 30 task (seed 19–48), 5 lượt/task, RNG seed `task_seed*1000+trial`.
- ChatGPT: trực tiếp nhận 10 map (seed 19–28), giới hạn bước và yêu cầu trả chuỗi U/D/L/R. Hai lượt cho mỗi map trong cùng phiên hội thoại, lưu câu trả lời thô trong `dataset/chatgpt_candidates.jsonl`. Không gọi API, không chỉnh đáp án sau khi chấm. Hai lượt không được coi là các phiên độc lập.

| Nguồn | Sinh | Giữ | Loại | Pass rate | Task có cả PASS/FAIL | Đường đi hợp lệ duy nhất theo task |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 150 | 90 | 60 | 60% | 21/30 | 76 |
| ChatGPT | 20 | 20 | 0 | 100% | 0/10 | 17 |

60 mẫu baseline bị loại do `goal_not_reached`: agent hết giới hạn bước trước khi đến đích. Tất cả mẫu được giữ trong `accepted.jsonl` và mẫu bị loại trong `rejected.jsonl` tương ứng. Mỗi dòng chứa seed, lưới, giới hạn, trial, câu trả lời, nguồn và kết quả. Các mẫu lặp vẫn được giữ để đo pass rate theo lượt.

## Chạy lại (Python 3.10+, thư viện chuẩn)

```sh
python -m unittest -v
python generate.py
python generate.py --candidates dataset/chatgpt_candidates.jsonl --output dataset/chatgpt
```

`dataset/summary.json` và `dataset/chatgpt/summary.json` được tính trực tiếp từ các mẫu. Lệnh cuối chấm lại câu trả lời ChatGPT đã lưu; để sinh mới, đưa các map từ `make_task(seed)` cùng giới hạn tới model với yêu cầu trả duy nhất chuỗi U/D/L/R, rồi ghi JSONL gồm `seed`, `trial`, `answer`.

## Giới hạn

ChatGPT giải hết tập thử nhỏ, nên chưa thể đánh giá khả năng phân biệt đúng/sai của nó trên task khó hơn. Baseline có cả PASS/FAIL nhưng chỉ là mô hình heuristic, không phải LLM. Không có map động, chuyển động chéo, chi phí địa hình hoặc kiểm tra tổng quát hóa trên test set riêng. Dataset phù hợp thử nghiệm học đường đi; chưa chứng minh cải thiện model sau huấn luyện.

AI usage: ChatGPT hỗ trợ viết code và soạn báo cáo.
