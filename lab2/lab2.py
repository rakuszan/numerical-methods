# Лаба 2. Поиск минимума без производной.

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def make_fx(f):
    # Повторно ту же точку не считаю.
    vals = {}
    calls = [0]

    def fx(x):
        if x in vals:
            return vals[x]
        calls[0] = calls[0] + 1
        vals[x] = f(x)
        return vals[x]

    return fx, calls


def itog(a, b, calls, it, stop, hist, fx):
    x = (a + b) / 2
    rez = {}
    rez["x"] = x
    rez["fx"] = fx(x)
    rez["a"] = a
    rez["b"] = b
    rez["it"] = it
    rez["nf"] = calls[0]
    rez["stop"] = stop
    rez["hist"] = hist
    return rez


def grid(f, a, b, eps, budget=None):
    fx, calls = make_fx(f)
    fx(a)
    fx(b)
    # Число узлов беру по шагу 2 * eps.
    n = int((b - a) / (2 * eps)) + 1
    if n < 2:
        n = 2
    stop = "точность"
    if budget is None and n > 100000:
        # Сетку не запускаю, пишу только число узлов.
        rez = {}
        rez["x"] = None
        rez["fx"] = None
        rez["a"] = a
        rez["b"] = b
        rez["it"] = 0
        rez["nf"] = n
        rez["stop"] = "превышен лимит"
        rez["hist"] = []
        return rez
    if budget is not None and n > budget - 1:
        n = budget - 1  # один вызов оставляю в запасе
        stop = "бюджет"
    luchshiy = a
    luchshee = fx(a)
    for i in range(n):
        x = a + (b - a) * i / (n - 1)
        y = fx(x)
        if y < luchshee:
            luchshee = y
            luchshiy = x
    hist = [(a, b, luchshiy, luchshiy, luchshee, luchshee)]
    return {"x": luchshiy, "fx": luchshee, "a": a, "b": b, "it": n,
            "nf": calls[0], "stop": stop, "hist": hist}


def dichotomy(f, a, b, eps, budget=None):
    fx, calls = make_fx(f)
    fx(a)
    fx(b)
    hist = []
    it = 0
    stop = "много шагов"
    while True:
        if b - a <= 2 * eps:
            stop = "точность"
            break
        if budget is not None and calls[0] + 2 > budget - 1:
            stop = "бюджет"
            break
        if it > 1000:
            break
        it = it + 1
        seredina = (a + b) / 2
        c = seredina - eps / 2
        d = seredina + eps / 2
        fc = fx(c)
        fd = fx(d)
        if fc <= fd:
            b = d
        else:
            a = c
        hist.append((a, b, c, d, fc, fd))
    return itog(a, b, calls, it, stop, hist, fx)


def golden(f, a, b, eps, budget=None):
    fx, calls = make_fx(f)
    fx(a)
    fx(b)
    zoloto = (math.sqrt(5) - 1) / 2
    c = b - zoloto * (b - a)
    d = a + zoloto * (b - a)
    fc = fx(c)
    fd = fx(d)
    hist = []
    it = 0
    stop = "много шагов"
    while True:
        if b - a <= 2 * eps:
            stop = "точность"
            break
        if budget is not None and calls[0] + 1 > budget - 1:
            stop = "бюджет"
            break
        if it > 1000:
            break
        it = it + 1
        # Одну из точек беру на следующий шаг.
        if fc <= fd:
            b = d
            d = c
            fd = fc
            c = b - zoloto * (b - a)
            fc = fx(c)
        else:
            a = c
            c = d
            fc = fd
            d = a + zoloto * (b - a)
            fd = fx(d)
        hist.append((a, b, c, d, fc, fd))
    return itog(a, b, calls, it, stop, hist, fx)


def fibonacci(f, a, b, eps, budget=None):
    fx, calls = make_fx(f)
    fx(a)
    fx(b)
    # Набираю числа Фибоначчи до нужного размера.
    F = [0, 1]
    while F[-1] < (b - a) / (2 * eps):
        F.append(F[-1] + F[-2])
    n = len(F) - 1
    if n < 3:
        n = 3
    if budget is not None and n > budget - 1:
        n = budget - 1
    c = a + F[n - 2] / F[n] * (b - a)
    d = a + F[n - 1] / F[n] * (b - a)
    fc = fx(c)
    fd = fx(d)
    hist = []
    it = 0
    stop = "кончились шаги"
    ostanovilis = False
    for i in range(1, n - 1):
        if b - a <= 2 * eps:
            stop = "точность"
            ostanovilis = True
            break
        if budget is not None and calls[0] + 1 > budget - 1:
            stop = "бюджет"
            ostanovilis = True
            break
        it = it + 1
        if fc <= fd:
            b = d
            d = c
            fd = fc
            c = a + F[n - i - 2] / F[n - i] * (b - a)
            fc = fx(c)
        else:
            a = c
            c = d
            fc = fd
            d = a + F[n - i - 1] / F[n - i] * (b - a)
            fd = fx(d)
        hist.append((a, b, c, d, fc, fd))
    if ostanovilis == False and stop == "кончились шаги":
        if b - a <= 2 * eps:
            stop = "точность"
    return itog(a, b, calls, it, stop, hist, fx)


def parabola(t1, t2, t3, f1, f2, f3):
    num = (t3 - t2) ** 2 * (f3 - f1) - (t3 - t1) ** 2 * (f3 - f2)
    den = 2 * ((t3 - t2) * (f3 - f1) - (t3 - t1) * (f3 - f2))
    if den == 0:
        return None
    return t3 - num / den


def brent(f, a, b, eps, budget=None):
    fx, calls = make_fx(f)
    fx(a)
    fx(b)
    dolya = (3 - math.sqrt(5)) / 2
    x = w = v = a + dolya * (b - a)
    fx_ = fw = fv = fx(x)
    hist = []
    it = 0
    stop = "много шагов"
    tipy_shagov = []
    while True:
        if b - a <= 2 * eps:
            stop = "точность"
            break
        if budget is not None and calls[0] + 1 > budget - 1:
            stop = "бюджет"
            break
        if it > 1000:
            break
        it = it + 1
        u = None
        if fv != fw and fw != fx_ and v != w and w != x:
            u = parabola(v, w, x, fv, fw, fx_)
        # Если вершина не подходит, беру золотое сечение.
        if u is None or u <= a or u >= b or abs(u - x) > (b - a) / 2:
            if x < (a + b) / 2:
                u = x + dolya * (b - x)
            else:
                u = x - dolya * (x - a)
            tipy_shagov.append("з")
        else:
            tipy_shagov.append("п")
        fu = fx(u)
        if fu <= fx_:
            if u < x:
                b = x
            else:
                a = x
            v = w
            w = x
            x = u
            fv = fw
            fw = fx_
            fx_ = fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v = w
                w = u
                fv = fw
                fw = fu
            elif fu <= fv or v == x or v == w:
                v = u
                fv = fu
        hist.append((a, b, x, u, fx_, fu))
    rez = itog(a, b, calls, it, stop, hist, fx)
    rez["типы шагов"] = tipy_shagov
    rez["парабол"] = tipy_shagov.count("п")
    rez["золотых"] = tipy_shagov.count("з")
    return rez


c = 0.37
r = 0.4
a0 = -2.0
b0 = 2.0


def f1(x):
    return x


def f2(x):
    return -x


def f3(x):
    return (x - c) ** 2


def f4(x):
    return abs(x - c)


def f5(x):
    return (x - c) ** 4


def f6(x):
    return (max(abs(x - c) - r, 0.0)) ** 2


def f0(x):
    return 1.0


def f7(x):
    return (x - 2) ** 2


funkcii = [("f1", f1), ("f2", f2), ("f3", f3),
           ("f4", f4), ("f5", f5), ("f6", f6)]
po_imenu = dict(funkcii)
# Минимум в одной точке записываю как [t, t].
Xstar = {"f1": [-2.0, -2.0], "f2": [2.0, 2.0], "f3": [c, c], "f4": [c, c],
         "f5": [c, c], "f6": [c - r, c + r], "f7": [2.0, 2.0]}
fstar = {"f1": -2.0, "f2": -2.0, "f3": 0.0, "f4": 0.0, "f5": 0.0,
         "f6": 0.0, "f7": 0.0}

metody = [("сетка", grid), ("дихотомия", dichotomy),
          ("золотое", golden), ("фибоначчи", fibonacci)]


def Ex(x, imya):
    lo, hi = Xstar[imya]
    if lo <= x <= hi:
        return 0.0
    return min(abs(x - lo), abs(x - hi))


def pechat(imya, metod, rez, zadanie):
    if rez["x"] is None:
        print(imya, metod, zadanie, "| около", rez["nf"], "обращений |", rez["stop"])
        return
    print(imya, metod, zadanie, "| Nf =", rez["nf"],
          "L =", round(rez["b"] - rez["a"], 10), "x =", round(rez["x"], 8),
          "Ex =", round(Ex(rez["x"], imya), 8),
          "Ef =", round(rez["fx"] - fstar[imya], 12), "|", rez["stop"])


print("П. 3: длина интервала и отношение длин")
for imya, metod, fail in [("дихотомия", dichotomy, "dihotomia"),
                          ("золотое", golden, "zolotoe"),
                          ("фибоначчи", fibonacci, "fibonacci")]:
    rez = metod(f3, a0, b0, 1e-6)
    L = []
    for shag in rez["hist"]:
        L.append(shag[1] - shag[0])
    print(imya, "итераций", len(L), "последняя длина", L[-1])
    plt.figure()
    plt.plot(range(len(L)), L, "o-")
    plt.xlabel("k")
    plt.ylabel("Lk")
    plt.grid(True)
    plt.savefig("L_" + fail + ".png")
    otn = []
    for i in range(1, len(L)):
        otn.append(L[i] / L[i - 1])
    plt.figure()
    plt.plot(range(1, len(otn) + 1), otn, "o-")
    plt.xlabel("k")
    plt.ylabel("Lk+1 / Lk")
    plt.grid(True)
    plt.savefig("r_" + fail + ".png")

print("П. 4.2: заданная точность")
for eps in [1e-2, 1e-4, 1e-6]:
    for imya, f in funkcii:
        for nazvanie, metod in metody:
            pechat(imya, nazvanie, metod(f, a0, b0, eps), "eps=" + str(eps))

print("Постоянная функция и граничный минимум")
rez = golden(f0, a0, b0, 1e-4)
print("f0: x =", rez["x"], "Nf =", rez["nf"], "|", rez["stop"])
rez = grid(f7, a0, b0, 1e-4)
print("(x-2)^2: x =", rez["x"], "Ex =", Ex(rez["x"], "f7"), "|", rez["stop"])

print("П. 4.3: заданный бюджет")
for N in [10, 20, 40]:
    for imya in ["f3", "f6"]:
        f = po_imenu[imya]
        for nazvanie, metod in metody:
            pechat(imya, nazvanie, metod(f, a0, b0, 1e-12, budget=N), "N=" + str(N))

print("П. 5: функция g")


def g(x):
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


for otrezok in [(a0, b0), (0.5, 2.0)]:
    print("отрезок", otrezok)
    for nazvanie, metod in metody:
        rez = metod(g, otrezok[0], otrezok[1], 1e-4)
        print(" ", nazvanie, "x =", round(rez["x"], 6), "f =", round(rez["fx"], 6),
              "L =", round(rez["b"] - rez["a"], 8), "|", rez["stop"])
        # В истории границы уже после шага.
        for i in range(len(rez["hist"])):
            shag = rez["hist"][i]
            if not (shag[0] <= 1.2 <= shag[1]):
                print("    минимум выкинут на шаге", i + 1,
                      "| значения в истории:", round(shag[4], 6), "и", round(shag[5], 6))
                break
        if nazvanie != "сетка":
            for i, shag in enumerate(rez["hist"], 1):
                print(f"    шаг {i}: [{shag[0]:.10f}; {shag[1]:.10f}]")

x_graf = []
for i in range(801):
    x_graf.append(a0 + i * 0.005)
y_graf = []
for x in x_graf:
    y_graf.append(g(x))
pravaya = next(i for i, x in enumerate(x_graf) if x >= 0.5)
for nachalo, fail in [(0, "g.png"), (pravaya, "g_pravaya.png")]:
    plt.figure()
    plt.plot(x_graf[nachalo:], y_graf[nachalo:])
    plt.xlabel("x")
    plt.ylabel("g(x)")
    plt.grid(True)
    plt.savefig(fail)

print("П. 6: масштабирование (B = 1e16 упирается в точность double)")
for imya in ["f3", "f5"]:
    f = po_imenu[imya]
    for A in [1e-12, 1.0, 1e12]:
        for B in [0.0, 1e16]:
            def ff(x):
                return A * f(x) + B
            rez = golden(ff, a0, b0, 1e-6)
            print(imya, "A =", A, "B =", B, "x =", round(rez["x"], 8),
                  "f(x) =", rez["fx"], "L =", round(rez["b"] - rez["a"], 8),
                  "Nf =", rez["nf"])

print("П. 7: Брент и золотое сечение")
for imya in ["f3", "f4", "f5"]:
    f = po_imenu[imya]
    for eps in [1e-4, 1e-6]:
        z = golden(f, a0, b0, eps)
        br = brent(f, a0, b0, eps)
        print(imya, "eps =", eps, "| золотое: Nf =", z["nf"],
              "L =", round(z["b"] - z["a"], 10), "Ex =", round(Ex(z["x"], imya), 10))
        print(imya, "eps =", eps, "| Брент: Nf =", br["nf"],
              "L =", round(br["b"] - br["a"], 10), "Ex =", round(Ex(br["x"], imya), 10),
              "| парабол:", br["парабол"], "золотых:", br["золотых"], "|", br["stop"])
        print("  типы шагов (з — золотое, п — парабола):", "".join(br["типы шагов"]))
