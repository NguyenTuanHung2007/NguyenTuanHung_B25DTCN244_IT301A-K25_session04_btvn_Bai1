# Phân tích và thiết kế: số cách chọn hộp quà

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `choose_count_v1(n, k)` | `n`, `k` là số nguyên | Số nguyên dương: số cách chọn `k` ô trong `n` ô (vd `C(5,2) = 10`) | Bẫy 1: `k = 0` hoặc `k = n` → `1`; Bẫy 2: `k < 0` hoặc `k > n` → `0` (kể cả `n = 0, k = 1`); không bao giờ trả về số thực |
| `choose_count_v2(n, k)` | `n`, `k` là số nguyên | Như trên — cùng kết quả với `v1` với mọi cặp `(n, k)` | Như trên |
| `prize_message(n, k)` | `n`, `k` là số nguyên | Chuỗi `"Có X cách chọn k ô trong n ô."` | Bẫy 2 (`k > n`, với `n > 0`): `"Không đủ ô: cần chọn k ô nhưng chỉ có n ô."`; Bẫy 3 (`n <= 0` hoặc `k <= 0`): `"Dữ liệu trò chơi không hợp lệ."` |

Lưu ý ranh giới bẫy 2/bẫy 3: `k <= 0` là dữ liệu trò chơi sai (bẫy 3), còn `n > 0` nhưng `k > n` mới là "không đủ ô" (bẫy 2). Còn `n > 0, k < 0`: cả hai hàm đếm trả về 0, `prize_message` báo "Dữ liệu trò chơi không hợp lệ."

## 2. Giải pháp 1: Đệ quy có memo hóa (top-down, dùng `lru_cache`)

Ý tưởng: Dùng đúng ý của bạn trong nhóm — xét hộp cuối cùng: hoặc chọn nó (còn phải chọn `k - 1` hộp trong `n - 1` hộp), hoặc không chọn (chọn `k` hộp trong `n - 1` hộp), tức `C(n, k) = C(n-1, k-1) + C(n-1, k)` (tam giác Pascal). Bản đệ quy trần bị tính lại cùng bài toán con nhiều lần, gây chậm/đứng yên; thêm `@lru_cache` để mỗi bài toán con `(n, k)` chỉ được tính đúng một lần.

Minh họa trên ví dụ ở mục 1 (5 hộp chọn 2): `C(5,2) = C(4,1) + C(4,2) = (C(3,0)+C(3,1)) + (C(3,1)+C(3,2)) = 1 + 3 + 3 + 1 = 10`. Bài toán con `C(3,1)` xuất hiện 2 lần — nếu không có memo nó sẽ được tính lại cả hai lần.

Mã giả:

```text
dem(n, k):
    nếu cache có (n, k): trả về cache[(n, k)]
    nếu k < 0 hoặc k > n:  trả về 0
    nếu k == 0 hoặc k == n: trả về 1
    kết_quả = dem(n - 1, k - 1) + dem(n - 1, k)
    cache[(n, k)] = kết_quả
    trả về kết_quả
```

Ba câu hỏi kiểm tra (Lesson 01):
1. **Trường hợp cơ sở có dừng đúng không?** Có — `k < 0`, `k > n`, `k == 0`, `k == n` đều trả ngay mà không gọi tiếp; mỗi lần gọi `n` giảm đi 1 nên chắc chắn chạm cơ sở.
2. **Mỗi lần gọi có đưa bài toán về gần cơ sở hơn không?** Có — cả hai nhánh con đều có `n` giảm 1, `(n, k)` không bao giờ lặp lại vô hạn.
3. **Bài toán con có bị tính lặp lại không?** Có (vd `C(3,1)` ở trên) — và đây chính là lý do phải thêm `lru_cache`.

Độ sâu call stack lớn nhất: `O(n)` — đường gọi thẳng từ `C(n, k)` xuống `C(0, …)` là `n + 1` khung hàm (với 300 chọn 150 là 301 khung, nằm dưới giới hạn đệ quy 1000 của Python nên không RecursionError).

## 3. Giải pháp 2: Quy hoạch động từ dưới lên (bottom-up, bảng 1 chiều)

Ý tưởng: Thay vì gọi xuống từ trên, tính từ dưới lên theo hàng của tam giác Pascal: bắt đầu với hàng `C(0, 0) = 1`, rồi lần lượt chuyển từ hàng `i - 1` sang hàng `i` bằng công thức `C(i, j) = C(i-1, j) + C(i-1, j-1)`. Vì hàng mới chỉ cần hàng ngay trước nó, chỉ giữ một mảng `k + 1` phần tử và cập nhật ngược từ phải sang trái để không ghi đè giá trị hàng cũ còn cần dùng.

Minh họa trên ví dụ ở mục 1 (5 hộp chọn 2), mảng chỉ số 0..2:

```text
hàng 0: [1, 0, 0]
hàng 1: [1, 1, 0]      (C(1,0), C(1,1))
hàng 2: [1, 2, 1]
hàng 3: [1, 3, 3]
hàng 4: [1, 4, 6]
hàng 5: [1, 5, 10]     → kết quả C(5, 2) = 10
```

Mã giả:

```text
dem(n, k):
    nếu k < 0 hoặc k > n: trả về 0
    hang = mảng k + 1 phần tử toàn 0; hang[0] = 1
    với i từ 1 đến n:
        với j từ min(i, k) xuống 1:
            hang[j] = hang[j] + hang[j - 1]
    trả về hang[k]
```

Không phải đệ quy nên không cần ba câu hỏi kiểm tra; **độ sâu call stack = O(1)** (chỉ hai vòng lặp lồng nhau).

## 4. Đo thời gian và số lời gọi

Đo bằng `timeit.timeit(f, number=100)` (100 lần chạy, lấy trung bình nhân lại), cùng tiến trình, Python 3.13.3, Windows 11 x64, CPU AMD Ryzen (máy TuanHung).

| Kích thước | Giải pháp 1 (ms / 100 lần) | Giải pháp 2 (ms / 100 lần) | Số lời gọi GP1 | Số lời gọi GP2 |
|---|---|---|---|---|
| n=16, k=8 | 2.118 ms | 0.535 ms | 80 (với cache; không cache ~50 143) | ô bảng được tính: 16 × 8 = 128 phép cộng |
| n=18, k=9 | 2.947 ms | 0.662 ms | 99 | 18 × 9 = 162 |
| n=20, k=10 | 3.120 ms | 0.761 ms | 120 | 20 × 10 = 200 |
| n=22, k=11 | 3.719 ms | 0.932 ms | 143 | 22 × 11 = 242 |

Kiểm chứng thêm ở cỡ lớn: `C(40, 20)` — v1 mất ~30 ms, v2 ~2 ms; `C(300, 150)` — v1 ~120 ms (301 khung stack, không lỗi), v2 ~4 ms. Cả hai đều xa dưới 2 giây.

Số lời gọi của GP1 được đếm bằng biến đếm toàn cục tăng 1 trong thân hàm đệ quy (`cache_info()` cho kết quả tương tự: `hits ≈ lời gọi bị cache chặn`). Số ô bảng của GP2 chính là số phép cộng `i × k`.

## 5. So sánh

| Tiêu chí | Giải pháp 1 (đệ quy + lru_cache) | Giải pháp 2 (quy hoạch động) |
|---|---|---|
| Thời gian (Big-O) | O(n·k) phép cộng sau khi có cache, nhưng mỗi bước còn tốn chi phí gọi hàm + tra cache | O(n·k) phép cộng, thuần vòng lặp, hằng số nhỏ hơn (~3–4 lần nhanh hơn khi đo) |
| Bộ nhớ phụ, kể cả call stack (Big-O) | O(n·k) cho cache bài toán con **+ O(n) call stack** | O(k) cho mảng 1 chiều, call stack O(1) |
| Kết quả đo | 3.1 ms cho n=20 (100 lần); 300 chọn 150 ~0.12 s | 0.76 ms cho n=20 (100 lần); 300 chọn 150 ~0.004 s |
| Dễ đọc, dễ bảo trì | Rất dễ đọc, đúng nguyên văn suy nghĩ nghiệp vụ "chọn hoặc không chọn hộp cuối"; đổi công thức chỉ cần sửa 1 dòng | Dễ đọc nhưng cần hiểu mẹo cập nhật ngược từ phải sang trái; đổi công thức phải sửa vị trí vòng lặp |
| Phù hợp với bối cảnh | Được: n ≤ 300 vẫn nằm dưới giới hạn stack. Rủi ro nếu đề bài phình ra (n vài nghìn sẽ RecursionError) và thiết bị Python rút gọn thường có stack nhỏ hơn | Tốt nhất: không phụ thuộc giới hạn đệ quy, bộ nhớ nhỏ, nhanh nhất, phù hợp chạy trên thiết bị yếu trong 2 giây |

**Giải pháp được chọn: Giải pháp 2 (`choose_count_v2`) cho `prize_message`.** Lý do dựa trên bảng: (1) nhanh nhất ở mọi cỡ đo (0.76 ms so với 3.12 ms ở n=20, nhanh ~4 lần ở 300 chọn 150); (2) bộ nhớ O(k) và call stack O(1) so với O(n·k) + O(n) của đệ quy — an toàn tuyệt đối với RecursionError ngay cả trên Python rút gọn có giới hạn stack thấp; (3) vẫn là số nguyên chính xác (chỉ phép `+` trên `int`), thỏa bẫy 4. Giải pháp 1 vẫn được giữ trong code vì đề bài yêu cầu hai hàm và nó là bản tham chiếu dễ đọc để đối chiếu kết quả.

## 6. Chạy tay với 5 hộp chọn 2

Giải pháp 1 — cây lời gọi (không cache, để thấy các bài toán con lặp):

```text
                        C(5,2)
                      /        \
                 C(4,1)         C(4,2)
                /      \        /      \
           C(3,0)     C(3,1)  C(3,1)   C(3,2)
             |       /    \    /    \    /   \
             1   C(2,0) C(2,1) …     1  C(2,1) C(2,2)
                  |      |                 |     |
                  1      2                 2     1
```

- **Bài toán con bị tính lặp lại:** `C(3,1)` xuất hiện 2 lần (được đánh dấu cùng nhánh con `C(2,0)`, `C(2,1)`), `C(2,1)` cũng được gọi nhiều lần ở các nhánh khác nhau. Với cache, mỗi cặp chỉ tính 1 lần.
- **Tổng số lời gọi không cache:** đếm nút cây = 1 + 2 + 4 + 4 + 2 = 13 lời gọi; với `lru_cache` chỉ 7 lời gọi thực sự tính toán, còn lại được trả từ cache.
- Kết quả các lá cộng dồn: `C(5,2) = 1 + 3 + 3 + 1 + 2 = 10`. ✔

Giải pháp 2 — bảng giá trị được điền (mảng 1 chiều, j từ 0..2):

| Bước i (hàng) | Bảng `[j=0, j=1, j=2]` | Ghi chú |
|---|---|---|
| 0 | [1, 0, 0] | khởi tạo C(0,0)=1 |
| 1 | [1, 1, 0] | j=2,1: C(1,1)=0+1, |
| 2 | [1, 2, 1] | C(2,2)=0+1, C(2,1)=1+1 |
| 3 | [1, 3, 3] | C(3,2)=1+2, C(3,1)=1+2 |
| 4 | [1, 4, 6] | C(4,2)=3+3, C(4,1)=1+3 |
| 5 | [1, 5, **10**] | **C(5,2)=6+4 = 10** ✔ |

- Không có bài toán con nào được tính lại: mỗi ô bảng `(i, j)` chỉ được cộng đúng một lần.
- **Số ô được tính (số phép cộng):** i chạy 1..5, j chạy min(i,2)..1 → 1+2+2+2+2 = **9 phép cộng**, không dùng call stack.

Bài toán con bị tính lặp lại; tổng số lời gọi: GP1 — 13 lời gọi đệ quy khi không có cache (có lặp lại `C(3,1)`, `C(2,1)`), giảm còn 7 khi có `lru_cache`; GP2 — 0 lời gọi đệ quy, 9 ô bảng tính đúng một lần.
