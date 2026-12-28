"""A plain referee that plays the game with a shuffled deck.

It shares no code with the solver on purpose: if both agree, a bug in either
one is unlikely.
"""
import random


def play_round(strategy, face_down, figures_in_deck=8, rng=random):
    """Play one round and return the list of seats that lose a life.

    ``strategy(seat, swapped, gave, card)`` returns True to swap. ``swapped``
    lists which earlier seats have swapped; ``gave`` is None or the card taken
    by the previous player.
    """
    normal = [rank for rank in range(1, 9) for _ in range(4)]
    rng.shuffle(normal)
    hands = [normal.pop() for _ in range(face_down)]
    deck = normal + ["figure"] * figures_in_deck
    swapped = []
    gave = None
    for seat in range(face_down):
        wants = strategy(seat, tuple(swapped), gave, hands[seat])
        gave = None
        if wants and seat + 1 < face_down:
            gave = hands[seat + 1]
            hands[seat], hands[seat + 1] = hands[seat + 1], hands[seat]
        elif wants:
            drawn = rng.choice(deck)
            if drawn != "figure":
                hands[seat] = drawn
        swapped.append(wants)
    lowest = min(hands)
    return [seat for seat, card in enumerate(hands) if card == lowest]


def loss_rates(strategy, face_down, rounds, figures_in_deck=8, seed=0):
    rng = random.Random(seed)
    lost = [0] * face_down
    for _ in range(rounds):
        for seat in play_round(strategy, face_down, figures_in_deck, rng):
            lost[seat] += 1
    return [x / rounds for x in lost]


def strategy_from_solution(solution):
    def strategy(seat, swapped, gave, card):
        bits = sum(1 << j for j, s in enumerate(swapped) if s)
        action = solution.policy[seat, bits, gave or 0, card]
        if action < 0:
            raise LookupError("situation never reached in equilibrium")
        return bool(action)

    return strategy
