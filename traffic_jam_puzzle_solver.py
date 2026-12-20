"""Traffic Jam Puzzle Solver - sliding-car puzzle with BFS solver.

Cars slide horizontally/vertically on a 6x6 grid; free the red car to the
exit. A breadth-first search finds a provably shortest solution.
Standard library only, non-interactive demo.
"""
from collections import deque
from dataclasses import dataclass

SIZE = 6
EXIT_ROW = 2


@dataclass(frozen=True)
class Car:
    name: str
    row: int
    col: int
    length: int
    horizontal: bool

    def cells(self):
        if self.horizontal:
            return [(self.row, self.col + i) for i in range(self.length)]
        return [(self.row + i, self.col) for i in range(self.length)]

    def moved(self, delta):
        if self.horizontal:
            return Car(self.name, self.row, self.col + delta, self.length, True)
        return Car(self.name, self.row + delta, self.col, self.length, False)


# Each puzzle: list of cars, first car "R" is the red car that must exit right.
PUZZLES = {
    "Easy warm-up": [
        Car("R", 2, 0, 2, True), Car("A", 0, 3, 3, False),
        Car("B", 4, 1, 2, True), Car("C", 1, 5, 2, False),
    ],
    "City gridlock": [
        Car("R", 2, 1, 2, True), Car("A", 0, 0, 2, True),
        Car("B", 0, 3, 3, False), Car("C", 1, 1, 2, False),
        Car("D", 3, 3, 2, True), Car("E", 4, 0, 3, True),
        Car("F", 3, 5, 3, False), Car("G", 5, 4, 2, True),
    ],
    "Rush hour": [
        Car("R", 2, 0, 2, True), Car("A", 0, 2, 2, False),
        Car("B", 0, 4, 2, True), Car("C", 1, 5, 3, False),
        Car("D", 3, 0, 3, True), Car("E", 3, 3, 2, False),
        Car("F", 4, 4, 2, True), Car("G", 5, 1, 2, True),
        Car("H", 1, 0, 2, True),
    ],
}


def occupied(cars, ignore=None):
    cells = {}
    for car in cars:
        if car.name == ignore:
            continue
        for cell in car.cells():
            cells[cell] = car.name
    return cells


def legal_moves(cars):
    """Yield (description, new_cars_tuple) for every 1-step slide."""
    taken = occupied(cars)
    for i, car in enumerate(cars):
        for delta, word in ((-1, "back"), (1, "forward")):
            nxt = car.moved(delta)
            cells = nxt.cells()
            if any(not (0 <= r < SIZE and 0 <= c < SIZE) for r, c in cells):
                continue
            if any(cell in taken and taken[cell] != car.name for cell in cells):
                continue
            new = list(cars)
            new[i] = nxt
            direction = ("left" if delta < 0 else "right") if car.horizontal else ("up" if delta < 0 else "down")
            yield f"{car.name} {direction}", tuple(new)


def is_solved(cars):
    red = cars[0]
    return red.row == EXIT_ROW and red.col + red.length - 1 == SIZE - 1


def solve(cars, max_states=200_000):
    """BFS for shortest solution. Returns (moves list, states explored)."""
    start = tuple(cars)
    if is_solved(start):
        return [], 1
    queue = deque([start])
    parent = {start: None}
    move_used = {}
    while queue and len(parent) < max_states:
        state = queue.popleft()
        for desc, nxt in legal_moves(state):
            if nxt not in parent:
                parent[nxt] = state
                move_used[nxt] = desc
                if is_solved(nxt):
                    moves, cur = [], nxt
                    while parent[cur] is not None:
                        moves.append(move_used[cur])
                        cur = parent[cur]
                    return list(reversed(moves)), len(parent)
                queue.append(nxt)
    return None, len(parent)


def compress(moves):
    """Merge consecutive slides of the same car: 'R right x3'."""
    out = []
    for m in moves:
        if out and out[-1][0] == m:
            out[-1][1] += 1
        else:
            out.append([m, 1])
    return [f"{m} x{n}" if n > 1 else m for m, n in out]


def render(cars):
    grid = [["." for _ in range(SIZE)] for _ in range(SIZE)]
    for car in cars:
        for r, c in car.cells():
            grid[r][c] = car.name
    lines = []
    for r, row in enumerate(grid):
        suffix = " ==> EXIT" if r == EXIT_ROW else ""
        lines.append(" ".join(row) + suffix)
    return "\n".join(lines)


def apply_moves(cars, moves):
    state = tuple(cars)
    for wanted in moves:
        for desc, nxt in legal_moves(state):
            if desc == wanted:
                state = nxt
                break
        else:
            raise ValueError(f"Illegal move in solution: {wanted}")
    return state


def difficulty(moves):
    n = len(moves)
    return "Easy" if n <= 6 else "Medium" if n <= 14 else "Hard" if n <= 25 else "Expert"


def main():
    print("=== TRAFFIC JAM PUZZLE SOLVER (BFS) ===")
    for name, cars in PUZZLES.items():
        print(f"\n--- Puzzle: {name} ({len(cars)} cars) ---")
        print(render(cars))
        moves, explored = solve(cars)
        if moves is None:
            print(f"No solution found (explored {explored} states)")
            continue
        final = apply_moves(cars, moves)
        assert is_solved(final), "solution verification failed"
        print(f"Shortest solution: {len(moves)} moves | states explored: {explored} | "
              f"difficulty: {difficulty(moves)}")
        print("Moves:", " -> ".join(compress(moves)))
        print("Solved board:")
        print(render(final))
    print("\nAll solutions verified by replaying moves.")


if __name__ == "__main__":
    main()
