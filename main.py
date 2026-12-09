import os


OPEN_BITS = bytes.maketrans(b".SE#\n", b"11100")


def corridor_bfs(grid, stride, start, goal):
    # A closed row above and below the input lets all four probes use offsets.
    wall_row = b"#" * stride
    cells = bytearray(wall_row + grid + wall_row)
    start += stride
    goal += stride
    cells[start] = 35
    cells[goal] = 46
    frontier = [start]
    distance = 0
    while frontier:
        distance += 1
        following = []
        for cell in frontier:
            for neighbor in (cell - 1, cell + 1, cell - stride, cell + stride):
                if cells[neighbor] == 46:
                    if neighbor == goal:
                        return distance
                    cells[neighbor] = 35
                    following.append(neighbor)
        frontier = following
    return -1


def shortest_path(grid, stride):
    # Newline bits are closed, so horizontal shifts cannot cross row boundaries.
    last = len(grid) - 1
    start = grid.index(b"S")
    goal = grid.index(b"E")
    front = 1 << (last - start)
    back = 1 << (last - goal)
    unseen = int(grid.translate(OPEN_BITS), 2) ^ front ^ back

    # Each expansion advances one side by one layer. A meeting therefore has
    # length equal to the total number of layers advanced on both sides.
    for distance in range(1, 2 * (len(grid) // stride + stride) + 1):
        adjacent = (front << 1) | (front >> 1) | (front << stride) | (front >> stride)
        if adjacent & back:
            return distance
        reached = adjacent & unseen
        if not reached:
            return -1
        unseen ^= reached
        front, back = back, reached
    # Bound the cost of scanning whole bitsets on long, narrow paths.
    return corridor_bfs(grid, stride, start, goal)


def solve(data):
    first = data.index(b"\n")
    count = int(data[:first])
    offset = first + 1
    answers = []
    for _ in range(count):
        header_end = data.index(b"\n", offset)
        rows, cols = map(int, data[offset:header_end].split())
        stride = cols + 1
        start = header_end + 1
        offset = start + rows * stride
        answers.append(str(shortest_path(data[start:offset], stride)))
    return ("\n".join(answers) + "\n").encode("ascii")


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, name), "rb") as source:
        answers = solve(source.read())

    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as target:
        os.fchmod(target.fileno(), 0o644)
        target.write(answers)


if __name__ == "__main__":
    main()
