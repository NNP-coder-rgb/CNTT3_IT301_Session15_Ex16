# Đề xuất và phân tích giải pháp: đối soát giỏ hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `same_items_v1` | `cart_a`, `cart_b` (`list[str]`) | `True` nếu hai giỏ có cùng các mã và cùng số lần xuất hiện; `False` nếu lệch | **Bẫy 1** (khác thứ tự): `True`<br>**Bẫy 2** (cùng mã, khác số lần): `False`<br>**Bẫy 3** (rỗng / khác độ dài): `True` khi đều rỗng; `False` khi khác độ dài<br>**Bẫy 4**: không sửa `cart_a`, `cart_b`<br>**Bẫy 5** (3.000 món gần xếp, 20 lần): `True` nhưng chậm (`> 1s`) |
| `same_items_v2` | `cart_a`, `cart_b` (`list[str]`) | Giống `same_items_v1` (`bool`) | Giống `same_items_v1` về giá trị trả về; riêng **Bẫy 5** hoàn thành rất nhanh (`< 1s`) |
| `compare_carts` | `cart_a`, `cart_b` (`list[str]`) | `"Khớp <n> món"` nếu khớp; `"Lệch món: cần đồng bộ lại"` nếu cùng số món nhưng lệch món | **Bẫy 1**: `"Khớp <n> món"`<br>**Bẫy 2**: `"Lệch món: cần đồng bộ lại"`<br>**Bẫy 3**: `"Khớp 0 món"` khi cùng rỗng; `"Lệch số món: ứng dụng <a>, web <b>"` khi khác độ dài<br>**Bẫy 4**: giữ nguyên 2 giỏ<br>**Bẫy 5**: `"Khớp 3000 món"`, 20 lần xong trong `0.021s` |

## 2. Giải pháp 1: Ghép cặp và đánh dấu (`same_items_v1`)

### Ý tưởng
Tạo mảng đánh dấu `used` gồm toàn `False` có cùng độ dài với `cart_b` để ghi nhớ vị trí nào đã được ghép. Với từng món trong `cart_a`, duyệt tuần tự `cart_b` tìm một món giống nó và chưa bị đánh dấu; nếu tìm thấy thì đánh dấu đã dùng, ngược lại hai giỏ bị lệch nên trả về `False` ngay.

### Minh họa trên kịch bản
- `app = ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"]`
- `web = ["SKU101", "SKU377", "SKU203", "SKU450", "SKU101"]`
- Khởi tạo `used = [False, False, False, False, False]`:
  1. `"SKU203"` khớp `web[2]` → `used = [F, F, T, F, F]`
  2. `"SKU101"` khớp `web[0]` → `used = [T, F, T, F, F]`
  3. `"SKU101"` bỏ qua `web[0]` (đã dùng), khớp `web[4]` → `used = [T, F, T, F, T]`
  4. `"SKU450"` khớp `web[3]` → `used = [T, F, T, T, T]`
  5. `"SKU377"` khớp `web[1]` → `used = [T, T, T, T, T]` → trả về `True`.

### Giải thuật từng bước
- **B1:** Nếu `len(cart_a) != len(cart_b)`, trả về `False`.
- **B2:** Tạo danh sách `used = [False] * len(cart_b)`.
- **B3:** Với mỗi `item` trong `cart_a`, đặt `found = False`.
- **B4:** Duyệt `j` từ `0` đến `len(cart_b) - 1`: nếu `not used[j]` và `cart_b[j] == item` thì đặt `used[j] = True`, `found = True` và dừng vòng lặp trong.
- **B5:** Nếu `not found`, trả về `False`. Sau khi duyệt hết `cart_a`, trả về `True`.

### Lưu đồ

```mermaid
flowchart TD
    S(["Bắt đầu"]) --> L{"len(cart_a) == len(cart_b)?"}
    L -- "Sai" --> F1(["Trả về False"])
    L -- "Đúng" --> U["used = [False] * n, i = 0"]
    U --> OA{"i < n?"}
    OA -- "Sai" --> T(["Trả về True"])
    OA -- "Đúng" --> INIT["found = False, j = 0"]
    INIT --> OB{"j < n?"}
    OB -- "Đúng" --> CHK{"not used[j] và cart_b[j] == cart_a[i]?"}
    CHK -- "Đúng" --> MARK["used[j] = True, found = True"] --> FND
    CHK -- "Sai" --> INCJ["j = j + 1"] --> OB
    OB -- "Sai" --> FND{"found?"}
    FND -- "Sai" --> F2(["Trả về False"])
    FND -- "Đúng" --> INCI["i = i + 1"] --> OA
```

## 3. Giải pháp 2: Sắp xếp chèn trên bản sao rồi so sánh (`same_items_v2`)

### Ý tưởng
Tạo bản sao của `cart_a` và `cart_b` để không làm đổi giỏ gốc, sau đó sắp xếp tăng dần cả hai bản sao bằng **sắp xếp chèn (Insertion Sort)**. Khi hai danh sách đã có thứ tự tăng dần, hai giỏ khớp nhau khi và chỉ khi mọi cặp phần tử ở cùng vị trí `i` đều bằng nhau.

### Minh họa trên kịch bản
- `app = ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"]`
- `web = ["SKU101", "SKU377", "SKU203", "SKU450", "SKU101"]`
- Sắp xếp chèn trên hai bản sao:
  - `sorted_a = ["SKU101", "SKU101", "SKU203", "SKU377", "SKU450"]`
  - `sorted_b = ["SKU101", "SKU101", "SKU203", "SKU377", "SKU450"]`
- So sánh từng vị trí `i = 0..4`: tất cả đều khớp → trả về `True`. Hai list gốc `app`, `web` giữ nguyên.

### Giải thuật từng bước
- **B1:** Nếu `len(cart_a) != len(cart_b)`, trả về `False`.
- **B2:** Sao chép `sorted_a = cart_a[:]` và sắp xếp tăng dần bằng Insertion Sort: với mỗi `i` từ `1` đến `n - 1`, dịch các phần tử đứng trước lớn hơn `key = sorted_a[i]` sang phải rồi chèn `key` vào đúng chỗ.
- **B3:** Thực hiện tương tự cho `sorted_b = cart_b[:]`.
- **B4:** Duyệt `i` từ `0` đến `n - 1`: nếu `sorted_a[i] != sorted_b[i]`, trả về `False`.
- **B5:** Nếu duyệt hết không thấy lệch, trả về `True`.

### Lưu đồ

```mermaid
flowchart TD
    S(["Bắt đầu"]) --> L{"len(cart_a) == len(cart_b)?"}
    L -- "Sai" --> F1(["Trả về False"])
    L -- "Đúng" --> CPA["sorted_a = _insertion_sort(cart_a)"]
    CPA --> CPB["sorted_b = _insertion_sort(cart_b)"]
    CPB --> I0["i = 0"]
    I0 --> LOOP{"i < n?"}
    LOOP -- "Sai" --> T(["Trả về True"])
    LOOP -- "Đúng" --> CMP{"sorted_a[i] != sorted_b[i]?"}
    CMP -- "Đúng" --> F2(["Trả về False"])
    CMP -- "Sai" --> INC["i = i + 1"] --> LOOP
```

## 4. Số phép so sánh và số đo

Dữ liệu đo: hai giỏ khớp nhau gồm `n` mã `SKU00000` .. `SKU<n-1>`.
- **Gần xếp theo mã**: `cart_b` đổi chỗ 1 cặp kề nhau `(10, 11)`.
- **Xáo trộn**: dùng `random.Random(16).shuffle(...)` cho cả hai giỏ.
- Đo thời gian bằng `timeit` (trung bình 10 lần với `n <= 1000`, 5 lần với `n = 2000`).

| Loại giỏ | n | Giải pháp 1 (số phép so sánh / `timeit`) | Giải pháp 2 (số phép so sánh / `timeit`) |
|---|---|---|---|
| Gần xếp theo mã | 500 | 501 ss mã *(125.250 lượt `used`)* / **3.13 ms** | 1.499 ss mã / **0.15 ms** |
| Gần xếp theo mã | 1.000 | 1.001 ss mã *(500.500 lượt `used`)* / **12.33 ms** | 2.999 ss mã / **0.29 ms** |
| Gần xếp theo mã | 2.000 | 2.001 ss mã *(2.001.000 lượt `used`)* / **54.43 ms** | 5.999 ss mã / **0.58 ms** |
| Xáo trộn (`seed=16`) | 500 | 61.589 ss mã *(125.250 lượt `used`)* / **5.38 ms** | 129.818 ss mã / **14.60 ms** |
| Xáo trộn (`seed=16`) | 1.000 | 251.210 ss mã *(500.500 lượt `used`)* / **22.42 ms** | 507.028 ss mã / **57.12 ms** |
| Xáo trộn (`seed=16`) | 2.000 | 980.629 ss mã *(2.001.000 lượt `used`)* / **85.70 ms** | 2.044.906 ss mã / **231.34 ms** |

**Đo riêng Bẫy 5 (`n = 3.000`, gần xếp theo mã, gọi 20 lần):**
- Giải pháp 1: **2.339 giây** *(không đạt yêu cầu `< 1 giây`)*
- Giải pháp 2 (`compare_carts`): **0.021 giây** *(đạt, nhanh hơn ~111 lần)*

*Lưu ý:* Với Giải pháp 1 trên giỏ gần xếp, điều kiện `not used[j]` giúp bỏ qua các phần tử đã ghép nên chỉ tốn `n + 1` phép so sánh chuỗi, nhưng vòng lặp trong vẫn luôn phải duyệt từ `j = 0` nên tốn tổng cộng $n(n+1)/2$ lượt kiểm tra `used[j]` ($O(n^2)$).

**Phiên bản Python, máy đo:** Python `3.14.2`, Windows 11 (`10.0.26300`), CPU `Intel(R) Core(TM) 5 210H`.

## 5. So sánh theo 5 tiêu chí

| Tiêu chí | Giải pháp 1 (Ghép cặp & đánh dấu) | Giải pháp 2 (Insertion Sort trên bản sao) |
|---|---|---|
| Thời gian (Big-O) | Tốt nhất: $O(n)$ *(lệch ngay món đầu)*<br>Xấu nhất: $O(n^2)$ *(khớp nhau, kể cả khi đã xếp)* | Tốt nhất: $O(n)$ *(giỏ đã / gần xếp theo mã)*<br>Xấu nhất: $O(n^2)$ *(giỏ xếp ngược / xáo trộn)* |
| Bộ nhớ phụ (Big-O) | $O(n)$ *(1 mảng boolean `used` kích thước $n$)* | $O(n)$ *(2 bản sao danh sách kích thước $n$)* |
| Kết quả đo | Gần xếp `n=2000`: **54.43 ms**; Bẫy 5: **2.339 s**<br>Xáo trộn `n=2000`: **85.70 ms** | Gần xếp `n=2000`: **0.58 ms** (~94x nhanh hơn); Bẫy 5: **0.021 s**<br>Xáo trộn `n=2000`: **231.34 ms** |
| Dễ đọc, dễ bảo trì | Rất ngắn (~12 dòng), dễ hiểu ngay lập tức | Dễ đọc, tách rõ hàm `_insertion_sort` nên dễ tái sử dụng và bảo trì |
| Phù hợp bối cảnh | **Không phù hợp**: không tận dụng được dữ liệu gần xếp, chậm ở giỏ sỉ lớn | **Rất phù hợp**: chạy $O(n)$ trên giỏ gần xếp theo mã, chịu tải tốt trước giờ mở sale |

## 6. Lựa chọn và lý do

- **Giải pháp chọn cho `compare_carts`:** **Giải pháp 2 (`same_items_v2` — Insertion Sort trên bản sao)**.
- **Lý do:** Trong bối cảnh Lazada, đa số giỏ hàng đã được kho gom gần theo mã và có giỏ sỉ hàng nghìn món. Giải pháp 2 tận dụng đúng tính chất này để đạt độ phức tạp $O(n)$ (nhanh hơn ~94 lần ở `n = 2.000` và chạy 20 lần `n = 3.000` chỉ mất `0.021 s`, vượt xa yêu cầu `< 1 s`), trong khi bộ nhớ phụ vẫn chỉ là $O(n)$ và không sửa giỏ gốc.
- **Nếu giỏ luôn xáo trộn, lựa chọn có đổi không?** **Có — đổi sang Giải pháp 1 (`same_items_v1`)** (trong phạm vi kiến thức đến buổi này). Khi dữ liệu luôn xáo trộn, cả hai đều là $O(n^2)$, nhưng Giải pháp 1 nhanh hơn ~2.7 lần ở `n = 2.000` (`85.70 ms` so với `231.34 ms`) vì chỉ so sánh khoảng một nửa số cặp mã, không phải dịch phần tử như Insertion Sort, tốn ít bộ nhớ phụ hơn (1 mảng `bool` thay vì 2 bản sao), và dừng sớm ngay khi gặp món lệch đầu tiên.

## 7. Chạy tay

Cặp giỏ dòng thứ hai của kịch bản:
- `cart_a = ["SKU101", "SKU101", "SKU203"]`
- `cart_b = ["SKU101", "SKU203", "SKU203"]`

### Chạy tay Giải pháp 1 (`same_items_v1`)
- Kiểm tra độ dài: `3 == 3`. Khởi tạo `used = [False, False, False]`.
- **Bước 1 (`item = "SKU101"` ở `cart_a[0]`):**
  - `j = 0`: `used[0]` là `False`, so sánh `"SKU101" == "SKU101"` → **khớp** (1 phép so sánh mã). Đánh dấu `used = [True, False, False]`.
- **Bước 2 (`item = "SKU101"` ở `cart_a[1]`):**
  - `j = 0`: `used[0]` là `True` → bỏ qua.
  - `j = 1`: `used[1]` là `False`, so sánh `"SKU203" == "SKU101"` → khác (2 phép so sánh mã).
  - `j = 2`: `used[2]` là `False`, so sánh `"SKU203" == "SKU101"` → khác (3 phép so sánh mã).
  - Hết `cart_b` nhưng `found = False` → dừng sớm, trả về `False`.
- **Dữ liệu trung gian cuối cùng:** `used = [True, False, False]`.
- **Tổng số phép so sánh:** **3 phép so sánh mã** *(và 4 lượt kiểm tra `used`)*. Kết quả: `"Lệch món: cần đồng bộ lại"`.

### Chạy tay Giải pháp 2 (`same_items_v2`)
- Kiểm tra độ dài: `3 == 3`.
- **Sắp xếp chèn bản sao `sorted_a` từ `["SKU101", "SKU101", "SKU203"]`:**
  - `i = 1` (`key = "SKU101"`): so sánh `"SKU101" > "SKU101"` → Sai (1).
  - `i = 2` (`key = "SKU203"`): so sánh `"SKU101" > "SKU203"` → Sai (2).
  - Sau khi xếp: `sorted_a = ["SKU101", "SKU101", "SKU203"]` *(2 phép so sánh)*.
- **Sắp xếp chèn bản sao `sorted_b` từ `["SKU101", "SKU203", "SKU203"]`:**
  - `i = 1` (`key = "SKU203"`): so sánh `"SKU101" > "SKU203"` → Sai (3).
  - `i = 2` (`key = "SKU203"`): so sánh `"SKU203" > "SKU203"` → Sai (4).
  - Sau khi xếp: `sorted_b = ["SKU101", "SKU203", "SKU203"]` *(2 phép so sánh)*.
- **So sánh từng vị trí:**
  - `i = 0`: `"SKU101" != "SKU101"` → Sai (khớp, 5).
  - `i = 1`: `"SKU101" != "SKU203"` → Đúng (lệch, 6) → dừng, trả về `False`.
- **Dữ liệu trung gian:** `sorted_a = ["SKU101", "SKU101", "SKU203"]`, `sorted_b = ["SKU101", "SKU203", "SKU203"]`.
- **Tổng số phép so sánh:** **6 phép so sánh mã**. Kết quả: `"Lệch món: cần đồng bộ lại"`.
