# Лаба 1
# 0**0 считаю за 1.

import time
from pathlib import Path

K = 500


def count_naive(a: int, b: int, c: int) -> int:
    cnt = 0
    for y in range(b):
        r = 1
        for _ in range(y):
            r = (r * a) % b
        if r == c:
            cnt += 1
    return cnt


def count_fastpow(a: int, b: int, c: int) -> int:
    cnt = 0
    for y in range(b):
        if pow(a, y, b) == c:
            cnt += 1
    return cnt


def count_iter(a: int, b: int, c: int) -> int:
    cnt = 0
    r = 1
    for y in range(b):
        if r == c:
            cnt += 1
        r = (r * a) % b
    return cnt


def Y(b):
    ys = set()  # из-за округления бывают повторы
    for i in range(K):
        ys.add(i * (b - 1) // (K - 1))
    return ys


def count_sp_naive(a: int, b: int, c: int) -> int:
    cnt = 0
    for y in Y(b):
        r = 1
        for _ in range(y):
            r = (r * a) % b
        if r == c:
            cnt += 1
    return cnt


def count_sp_fastpow(a: int, b: int, c: int) -> int:
    cnt = 0
    for y in Y(b):
        if pow(a, y, b) == c:
            cnt += 1
    return cnt


def count_sp_iter(a: int, b: int, c: int) -> int:
    ys = Y(b)
    cnt = 0
    r = 1
    for y in range(b):
        if y in ys and r == c:
            cnt += 1
        r = (r * a) % b
    return cnt


def measure(f, a, b, c):
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        f(a, b, c)
        times.append(time.perf_counter() - t0)
    return min(times)

def neighbors(a, b, c):
    res = [((a + 1) % b, b, c), ((a - 1) % b, b, c),
           (a, b, (c + 1) % b), (a, b, (c - 1) % b),
           (a % (b + 1), b + 1, c % (b + 1))]
    if b > 2:
        res.append((a % (b - 1), b - 1, c % (b - 1)))
    return res


def S(p, p2, schet=count_fastpow):
    a, b, c = p
    a2, b2, c2 = p2
    n1 = schet(a, b, c)
    n2 = schet(a2, b2, c2)
    r1 = abs(a2 - a) / max(abs(a), 1)
    r2 = abs(b2 - b) / max(abs(b), 1)
    r3 = abs(c2 - c) / max(abs(c), 1)
    znam = max(r1, r2, r3)
    if znam == 0:
        return None
    return (abs(n2 - n1) / max(n1, 1)) / znam


def kappa(p, schet=count_fastpow):
    worst = 0
    for p2 in neighbors(*p):
        s = S(p, p2, schet)
        if s is not None and s > worst:
            worst = s
    return worst


def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir = Path(__file__).resolve().parent

    print("Проверочная таблица")
    proverka = [(2, 7, 4, 2), (2, 7, 3, 0), (3, 11, 1, 1),
                (0, 7, 0, 1), (0, 7, 1, 1)]
    print("a  b  c | naive fastpow iter | в методичке | сходится?")
    for a, b, c, expected in proverka:
        n1 = count_naive(a, b, c)
        n2 = count_fastpow(a, b, c)
        n3 = count_iter(a, b, c)
        verno = "да" if n1 == n2 == n3 == expected else "нет"
        print(a, b, c, "|", n1, n2, n3, "|", expected, "|", verno)

    print("Проверка совпадения функций на b = 2..60")
    rashozhdeniy = 0
    for b in range(2, 61):
        for a in range(b):
            for c in range(b):
                n1 = count_naive(a, b, c)
                n2 = count_fastpow(a, b, c)
                n3 = count_iter(a, b, c)
                if not (n1 == n2 == n3):
                    rashozhdeniy += 1
                    print("расхождение", a, b, c, n1, n2, n3)
    print("всего расхождений:", rashozhdeniy)

    print("Замеры времени (полный диапазон)")
    moduli = [100, 300, 1000, 3000, 10000]
    t_naive, t_fast, t_iter = [], [], []
    for b in moduli:
        print("b =", b)
        t1 = measure(count_naive, 2, b, 1)
        t2 = measure(count_fastpow, 2, b, 1)
        t3 = measure(count_iter, 2, b, 1)
        print(f"  naive {t1:.6f}  fastpow {t2:.6f}  iter {t3:.6f}")
        t_naive.append(t1)
        t_fast.append(t2)
        t_iter.append(t3)
    print(f"naive медленнее iter в {t_naive[-1] / t_iter[-1]:.1f} раз при b = {moduli[-1]}")
    print(f"оценка naive при b = 100000: {t_naive[-1] * 100:.1f} с")

    plt.figure(figsize=(6, 3.5))
    plt.loglog(moduli, t_naive, ".-", label="naive")
    plt.loglog(moduli, t_fast, ".-", label="fastpow")
    plt.loglog(moduli, t_iter, ".-", label="iter")
    plt.xlabel("b")
    plt.ylabel("Время, с")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(output_dir / "time_full.png")
    plt.close()

    print("Таблицы возмущений")
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            print(f"a = {a}, b = {b}")
            print(" c |  N | N(c+1) | N(a-1) N(a+1) | N(b-1) N(b+1)")
            for c in range(b):
                n = count_fastpow(a, b, c)
                a_plus, a_minus, c_plus, _, b_plus, b_minus = neighbors(a, b, c)
                n_c = count_fastpow(*c_plus)
                n_a_minus = count_fastpow(*a_minus)
                n_a_plus = count_fastpow(*a_plus)
                n_b_minus = count_fastpow(*b_minus)
                n_b_plus = count_fastpow(*b_plus)
                jump = "  <-- скачок по c" if n_c != n else ""
                print(c, "|", n, "|", n_c, "|", n_a_minus, n_a_plus, "|",
                      n_b_minus, f"{n_b_plus}{jump}")

    print("Каппа в 10 точках")
    tochki = [(2, 7, 4), (2, 7, 3), (3, 11, 1), (5, 13, 6), (2, 17, 8),
              (4, 9, 0), (0, 7, 0), (0, 7, 1), (6, 11, 0), (10, 17, 16)]
    for p in tochki:
        print(p, "N =", count_fastpow(*p), "каппа =", kappa(p))

    print("N = 0, но при возмущении N > 0")
    primery = [((1, 2, 0), (0, 2, 0)), ((0, 3, 2), (2, 3, 2)),
               ((1, 3, 0), (0, 3, 0))]
    for p, p2 in primery:
        print("p =", p, "p' =", p2, "N =", count_fastpow(*p),
              "N(p') =", count_fastpow(*p2), "строгая S = +∞",
              "S по регуляризованной формуле =", S(p, p2))

    print("Мини-исследование при b <= 50")
    luchshaya = None
    luchshaya_k = -1
    ustoychivaya = None
    vse_N = []
    doli_b = list(range(2, 51))
    doli_dN = []
    for b in doli_b:
        est_dN = 0
        for a in range(b):
            for c in range(b):
                p = (a, b, c)
                vse_N.append(count_fastpow(*p))
                k = kappa(p)
                if k > luchshaya_k:
                    luchshaya_k = k
                    luchshaya = p
                if k > 0:
                    est_dN += 1
                elif ustoychivaya is None:
                    ustoychivaya = p
        doli_dN.append(est_dN / b**2)

    print("всего точек:", len(vse_N))
    print("точек с N = 0:", vse_N.count(0))
    print("точек с N >= 2:", sum(n >= 2 for n in vse_N))
    print("максимальная каппа:", luchshaya_k, "в точке", luchshaya)
    print("точка, устойчивая ко всем возмущениям:", ustoychivaya)

    plt.figure(figsize=(6, 3.5))
    bins = [n - 0.5 for n in range(max(vse_N) + 2)]
    plt.hist(vse_N, bins=bins)
    plt.xlabel("N")
    plt.ylabel("Количество точек")
    plt.tight_layout()
    plt.savefig(output_dir / "gist_N.png")
    plt.close()

    plt.figure(figsize=(6, 3.5))
    plt.plot(doli_b, doli_dN, ".-")
    plt.xlabel("b")
    plt.ylabel("Доля точек, где N меняется")
    plt.ylim(0, 1.05)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(output_dir / "doli_dN.png")
    plt.close()

    print("Проверка разреженных функций")
    print("a  b  c | naive fastpow iter | совпадение")
    for b in [10, 50, 137, 1000, 10**5]:
        for a, c in [(2, 1), (3, 5), (0, 0)]:
            n1 = count_sp_naive(a, b, c)
            n2 = count_sp_fastpow(a, b, c)
            n3 = count_sp_iter(a, b, c)
            print(a, b, c, "|", n1, n2, n3, "|", "да" if n1 == n2 == n3 else "расхождение")

    print("Замеры времени (разреженный набор)")
    last_naive = last_iter = 0
    last_sum = last_b = 1
    for b in [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]:
        print("b =", b)
        # Время растёт примерно как сумма y.
        total = sum(Y(b))
        estimate = last_naive * total / last_sum
        if estimate > 60:
            print(f"  naive: не выполнять (оценка {estimate:.3g} с)")
        else:
            last_naive = measure(count_sp_naive, 2, b, 1)
            last_sum = total
            print(f"  naive: {last_naive:.6f} с")

        t = measure(count_sp_fastpow, 2, b, 1)
        print(f"  fastpow: {t:.6f} с")

        # Тут время растёт примерно как b.
        estimate = last_iter * b / last_b
        if estimate > 60:
            print(f"  iter: не выполнять (оценка {estimate:.3g} с)")
        else:
            last_iter = measure(count_sp_iter, 2, b, 1)
            last_b = b
            print(f"  iter: {last_iter:.6f} с")

    print("Каппа в разреженной модели")
    for b in [10**6, 10**9, 10**12]:
        p = (2, b, 1)
        print(f"b = {b}, a = 2, c = 1 | Nsp = {count_sp_fastpow(*p)} | "
              f"каппа = {kappa(p, count_sp_fastpow):.8g}")
        for p2 in neighbors(*p):
            print(f"  p' = {p2}, Nsp = {count_sp_fastpow(*p2)}, S = {S(p, p2, count_sp_fastpow):.8g}")

    print("Примеры при b = 10^12 и c = 1")
    b = 10**12
    for a in [0, 1, 2, b - 1]:
        print(f"a = {a}, Nsp = {count_sp_fastpow(a, b, 1)}")


if __name__ == "__main__":
    main()
