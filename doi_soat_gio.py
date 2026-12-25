"""Đối soát giỏ hàng giữa ứng dụng và trang web Lazada."""


def _insertion_sort(items):
    """Trả về bản sao đã sắp xếp tăng dần bằng sắp xếp chèn (Insertion Sort).

    Ý tưởng: duyệt từng phần tử từ vị trí 1 và chèn vào đúng chỗ trong phần đã xếp bên trái.
    Độ phức tạp: tốt nhất O(n) khi gần có thứ tự, xấu nhất O(n^2); bộ nhớ phụ O(n).
    """
    copied = items[:]
    for i in range(1, len(copied)):
        current_item = copied[i]
        j = i - 1
        while j >= 0 and copied[j] > current_item:
            copied[j + 1] = copied[j]
            j -= 1
        copied[j + 1] = current_item
    return copied


def same_items_v1(cart_a, cart_b):
    """Giải pháp 1 (ghép cặp và đánh dấu): True nếu hai giỏ có đúng các món như nhau (kể cả số lần).

    Ý tưởng: dùng mảng `used` đánh dấu các vị trí đã ghép ở `cart_b`; với mỗi món ở `cart_a`,
    tìm một món giống nó chưa được đánh dấu ở `cart_b`. Không sửa hai giỏ đầu vào.
    Độ phức tạp: tốt nhất O(n) (lệch ngay ở món đầu), xấu nhất O(n^2); bộ nhớ phụ O(n).
    """
    if len(cart_a) != len(cart_b):
        return False

    used = [False] * len(cart_b)
    for item in cart_a:
        found = False
        for j in range(len(cart_b)):
            if not used[j] and cart_b[j] == item:
                used[j] = True
                found = True
                break
        if not found:
            return False
    return True


def same_items_v2(cart_a, cart_b):
    """Giải pháp 2 (sắp xếp chèn trên bản sao rồi so sánh): True nếu hai giỏ khớp hoàn toàn.

    Ý tưởng: sao chép hai giỏ, sắp xếp tăng dần bằng sắp xếp chèn (Insertion Sort), rồi
    so sánh từng cặp phần tử ở cùng vị trí. Không sửa hai giỏ đầu vào.
    Độ phức tạp: tốt nhất O(n) (giỏ đã/gần xếp theo mã), xấu nhất O(n^2); bộ nhớ phụ O(n).
    """
    if len(cart_a) != len(cart_b):
        return False

    sorted_a = _insertion_sort(cart_a)
    sorted_b = _insertion_sort(cart_b)
    for i in range(len(sorted_a)):
        if sorted_a[i] != sorted_b[i]:
            return False
    return True


def compare_carts(cart_a, cart_b):
    """Trả về dòng kết quả đối soát hai giỏ hàng, dùng giải pháp 2 (`same_items_v2`).

    Ý tưởng: kiểm tra số lượng món trước để loại nhanh trường hợp lệch độ dài, sau đó đối soát
    bằng `same_items_v2` vì giỏ hàng Lazada gần như đã xếp theo mã.
    Độ phức tạp: O(1) khi khác độ dài; tốt nhất O(n), xấu nhất O(n^2); bộ nhớ phụ O(n).
    """
    count_a = len(cart_a)
    count_b = len(cart_b)
    if count_a != count_b:
        return f"Lệch số món: ứng dụng {count_a}, web {count_b}"
    if same_items_v2(cart_a, cart_b):
        return f"Khớp {count_a} món"
    return "Lệch món: cần đồng bộ lại"


if __name__ == "__main__":
    app = ["SKU203", "SKU101", "SKU101", "SKU450", "SKU377"]
    web = ["SKU101", "SKU377", "SKU203", "SKU450", "SKU101"]
    print(compare_carts(app, web), same_items_v1(app, web), same_items_v2(app, web))
    print(compare_carts(["SKU101", "SKU101", "SKU203"], ["SKU101", "SKU203", "SKU203"]))
    print(compare_carts(app, web[:4]))
    print(compare_carts([], []))
    print("Giỏ ứng dụng:", app)
