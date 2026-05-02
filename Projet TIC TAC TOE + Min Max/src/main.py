from math import inf
from time import time
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from functools import lru_cache

class TicTacToeN:
    def __init__(self, n):
        self.n = n

    def empty_state(self):
        return tuple(' ' for _ in range(self.n * self.n))

    def actions(self, state):
        return [i for i, cell in enumerate(state) if cell == ' ']

    def result(self, state, action, player):
        new_state = list(state)
        new_state[action] = player
        return tuple(new_state)

    def test_terminal(self, state):
        return self.utility(state) != 0 or ' ' not in state

    def utility(self, state):
        n = self.n
        lines = []

        # lignes
        for i in range(n):
            lines.append(state[i*n:(i+1)*n])

        # colonnes
        for i in range(n):
            lines.append(tuple(state[i+j*n] for j in range(n)))

        # diagonales
        lines.append(tuple(state[i*(n+1)] for i in range(n)))
        lines.append(tuple(state[(i+1)*(n-1)] for i in range(n)))

        for line in lines:
            if all(c == 'X' for c in line):
                return 1
            if all(c == 'O' for c in line):
                return -1

        return 0


def minimax(game, state, player):
    @lru_cache(None)
    def solve(state, player):
        if game.test_terminal(state):
            return game.utility(state)

        if player == "MAX":
            value = -inf
            for action in game.actions(state):
                value = max(value, solve(game.result(state, action, 'X'), "MIN"))
            return value
        else:
            value = inf
            for action in game.actions(state):
                value = min(value, solve(game.result(state, action, 'O'), "MAX"))
            return value

    return solve(state, player)


def alpha_beta(game, state, player):
    @lru_cache(None)
    def solve(state, player, alpha, beta):
        if game.test_terminal(state):
            return game.utility(state)

        if player == "MAX":
            value = -inf
            for action in game.actions(state):
                value = max(value, solve(game.result(state, action, 'X'), "MIN", alpha, beta))
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value
        else:
            value = inf
            for action in game.actions(state):
                value = min(value, solve(game.result(state, action, 'O'), "MAX", alpha, beta))
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value

    return solve(state, player, -inf, inf)


Ns = [i for i in range(2, 5)]
temps_minimax = []
temps_alpha_beta = []

for n in Ns:
    game = TicTacToeN(n)
    initial = game.empty_state()

    start = time()
    minimax(game, initial, "MAX")
    end = time()
    temps_minimax.append(end - start)

    start = time()
    alpha_beta(game, initial, "MAX")
    end = time()
    temps_alpha_beta.append(end - start)

print("temps min max", temps_minimax)
print("temps alpha beta", temps_alpha_beta)
temps_minimax = [t * 1000 for t in temps_minimax]
temps_alpha_beta = [t * 1000 for t in temps_alpha_beta]
plt.plot(Ns, temps_minimax, marker='o', label="Minimax")
plt.plot(Ns, temps_alpha_beta, marker='o', label="Alpha-Beta")

plt.xlabel("Taille N")
plt.ylabel("Temps (ms)")
plt.title("Minimax vs Alpha-Beta optimisé")

plt.legend()
plt.grid(True)

plt.gca().xaxis.set_major_locator(MaxNLocator(integer=True))
plt.gca().yaxis.set_major_locator(MaxNLocator(integer=True))
plt.show()
