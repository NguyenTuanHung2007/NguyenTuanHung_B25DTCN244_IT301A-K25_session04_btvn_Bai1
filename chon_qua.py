from functools import lru_cache


def choose_count_v1(n, k):
    @lru_cache(maxsize=None)
    def _dem(n, k):
        if k < 0 or k > n:
            return 0
        if k == 0 or k == n:
            return 1
        return _dem(n - 1, k - 1) + _dem(n - 1, k)

    return _dem(n, k)


def choose_count_v2(n, k):
    if k < 0 or k > n:
        return 0
    # hang[j] = C(i, j) sau khi xử lý xong i hộp; khởi tạo i = 0: C(0, 0) = 1.
    hang = [0] * (k + 1)
    hang[0] = 1
    for i in range(1, n + 1):
        # Cập nhật ngược từ j = min(i, k) về 1: C(i, j) = C(i-1, j) + C(i-1, j-1).
        for j in range(min(i, k), 0, -1):
            hang[j] += hang[j - 1]
    return hang[k]


@lru_cache(maxsize=None)
def prize_message(n, k):
    if n <= 0 or k <= 0:
        return "Dữ liệu trò chơi không hợp lệ."
    if k > n:
        return "Không đủ ô: cần chọn %d ô nhưng chỉ có %d ô." % (k, n)
    return "Có %d cách chọn %d ô trong %d ô." % (choose_count_v2(n, k), k, n)


if __name__ == "__main__":
    print(prize_message(5, 2))
    print(prize_message(10, 10))
    print(prize_message(4, 6))
    print(prize_message(0, 1))
    print(prize_message(40, 20))
    print(prize_message(60, 30))
