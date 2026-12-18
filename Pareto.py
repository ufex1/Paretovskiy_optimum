from itertools import product
from collections import deque


def read_positive_int(prompt):
    while True:
        try:
            number = int(input(prompt))
            if number > 0:
                return number
        except ValueError:
            pass
        print("Введите целое число больше нуля.")


def input_criteria():
    k = read_positive_int("Введите количество критериев: ")
    scales = []
    directions = []

    for i in range(k):
        while True:
            try:
                low, high = map(int, input(
                    f"Границы критерия {i + 1} (от до): "
                ).split())
                if low <= high:
                    break
            except ValueError:
                pass
            print("Введите два целых числа, первое не больше второго.")

        while True:
            direction = input("Направление (max/min): ").strip().lower()
            if direction in ("max", "min"):
                break
            print("Введите max или min.")

        if direction == "max":
            scales.append(range(low, high + 1))
        else:
            scales.append(range(high, low - 1, -1))
        directions.append(direction)

    return scales, directions


def input_alternatives(scales):
    count = read_positive_int("Введите количество альтернатив: ")
    alternatives = []
    seen = set()

    for i in range(count):
        while True:
            try:
                vector = tuple(map(int, input(f"Альтернатива {i + 1}: ").split()))
                if len(vector) == len(scales) and all(
                    vector[j] in scales[j] for j in range(len(scales))
                ):
                    break
            except ValueError:
                pass
            print("Введите целые оценки по всем критериям в заданных границах.")

        if vector not in seen:
            alternatives.append(vector)
            seen.add(vector)
        else:
            print("Повторяющийся вектор не учитывается повторно.")

    return alternatives


def dominates(a, b, directions):
    strictly_better = False

    for i in range(len(directions)):
        if directions[i] == "max":
            if a[i] < b[i]:
                return False
            if a[i] > b[i]:
                strictly_better = True
        else:
            if a[i] > b[i]:
                return False
            if a[i] < b[i]:
                strictly_better = True

    return strictly_better


def build_graph(vertices, directions):
    n = len(vertices)
    graph = [[] for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if i != j and dominates(vertices[j], vertices[i], directions):
                graph[i].append(j)

    return graph


def find_pareto(vertices, graph):
    pareto = []
    for i in range(len(vertices)):
        if not graph[i]:
            pareto.append(vertices[i])
    return pareto


def build_bipartite_graph(order_graph):
    n = len(order_graph)
    S = 2 * n
    F = 2 * n + 1
    graph = [[] for _ in range(2 * n + 2)]

    for i in range(n):
        graph[S].append(i)
        graph[n + i].append(F)

        for j in order_graph[i]:
            graph[i].append(n + j)

    return graph, S, F


def find_path(graph, S, F):
    parent = [-1] * len(graph)
    parent[S] = S
    queue = deque([S])

    while queue and parent[F] == -1:
        u = queue.popleft()

        for v in graph[u]:
            if parent[v] == -1:
                parent[v] = u
                queue.append(v)
                if v == F:
                    break

    if parent[F] == -1:
        return None

    path = []
    current = F
    while current != S:
        path.append(current)
        current = parent[current]
    path.append(S)
    path.reverse()
    return path


def maximum_matching(order_graph):
    n = len(order_graph)
    graph, S, F = build_bipartite_graph(order_graph)

    while True:
        path = find_path(graph, S, F)
        if path is None:
            break

        for i in range(len(path) - 1):
            u = path[i]
            v = path[i + 1]
            graph[u].remove(v)

            if u != S and v != F:
                graph[v].append(u)

    matching = []
    for right in range(n, 2 * n):
        for left in graph[right]:
            if 0 <= left < n:
                matching.append((left, right - n))

    matching.sort()
    return matching


def restore_chains(vertices, matching):
    n = len(vertices)
    successor = [-1] * n
    has_previous = [False] * n

    for u, v in matching:
        successor[u] = v
        has_previous[v] = True

    chains = []
    for i in range(n):
        if not has_previous[i]:
            chain = []
            current = i
            while current != -1:
                chain.append(vertices[current])
                current = successor[current]
            chains.append(chain)

    return chains


def calculate_width(scales, directions):
    k = len(scales)
    n = 1
    for scale in scales:
        n *= len(scale)

    if k == 1:
        width = 1
        chains = [[(value,) for value in scales[0]]]
    elif k == 2:
        width = min(len(scales[0]), len(scales[1]))

        if len(scales[0]) <= len(scales[1]):
            chains = [[(a, b) for b in scales[1]] for a in scales[0]]
        else:
            chains = [[(a, b) for a in scales[0]] for b in scales[1]]
    else:
        vertices = list(product(*scales))
        order_graph = build_graph(vertices, directions)
        matching = maximum_matching(order_graph)
        width = n - len(matching)
        chains = restore_chains(vertices, matching)

        pairs = [(vertices[u], vertices[v]) for u, v in matching]
        return n, width, pairs, chains

    pairs = []
    for chain in chains:
        for i in range(len(chain) - 1):
            pairs.append((chain[i], chain[i + 1]))
    return n, width, pairs, chains


def main():
    scales, directions = input_criteria()

    while True:
        answer = input("Ввести конкретные альтернативы? (да/нет): ").strip().lower()
        if answer in ("да", "нет"):
            break
        print("Введите да или нет.")

    if answer == "да":
        X = input_alternatives(scales)
        graph_X = build_graph(X, directions)
        pareto = find_pareto(X, graph_X)
        print("\nПаретовский оптимум множества X:")
        for vector in pareto:
            print(vector)
        print("Количество различных альтернатив в X:", len(X))
        print("Мощность Паретовского оптимума |P(X)|:", len(pareto))

    n, width, matching, chains = calculate_width(scales, directions)

    print("\nКоличество возможных векторов Q:", n)
    print("Мощность максимального паросочетания:", len(matching))
    print("Максимальное паросочетание (левая копия -> правая копия):")
    for a, b in matching:
        print(f"{a}_L -> {b}_R")
    if not matching:
        print("Паросочетание пустое.")

    print("\nМинимальное разбиение Q на цепи (от худшего к лучшему):")
    for i, chain in enumerate(chains, 1):
        print(f"Цепь {i}: " + " -> ".join(map(str, chain)))

    print("\nМинимальное количество цепей:", len(chains))
    print("Ширина графа порядка b(Q):", width)
    print("Точная верхняя оценка мощности Паретовского оптимума:", width)


if __name__ == "__main__":
    main()
