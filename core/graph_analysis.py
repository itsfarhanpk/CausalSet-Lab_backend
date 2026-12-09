import numpy as np


def longest_chain(hasse: np.ndarray) -> dict[str, object]:
    count = len(hasse)
    depth = [1] * count
    parent: list[int | None] = [None] * count
    for source in range(count):
        for target in np.flatnonzero(hasse[source]):
            candidate = depth[source] + 1
            if candidate > depth[int(target)]:
                depth[int(target)] = candidate
                parent[int(target)] = source

    if not depth:
        return {"length": 0, "nodes": []}
    endpoint = int(np.argmax(depth))
    chain = []
    current: int | None = endpoint
    while current is not None:
        chain.append(current)
        current = parent[current]
    chain.reverse()
    return {"length": len(chain), "nodes": chain}


def relation_count(relations: np.ndarray) -> int:
    return int(np.count_nonzero(relations))
