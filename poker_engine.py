"""
Poker Analytics Engine — Monte Carlo Equity & EV Calculator
============================================================
Uses the `treys` library for hand evaluation.
Showcases: Monte Carlo simulation, statistical analysis,
combinatorics, and data-driven decision making.
"""

import json
import sys
import itertools
import random
from collections import Counter
from treys import Card, Evaluator, Deck

evaluator = Evaluator()

# ── Card helpers ────────────────────────────────────────────
RANKS = "23456789TJQKA"
SUITS = "shdc"

def parse_card(s: str) -> int:
    """Accept flexible input like 'As', 'as', 'AS' → treys int."""
    s = s.strip()
    if len(s) != 2:
        raise ValueError(f"Invalid card: {s}")
    rank = s[0].upper()
    suit = s[1].lower()
    return Card.new(rank + suit)

def card_str(c: int) -> str:
    return Card.int_to_str(c)

def pretty(c: int) -> str:
    return Card.int_to_pretty_str(c)

# ── Monte Carlo Equity Calculator ──────────────────────────
def monte_carlo_equity(
    hero_hand: list[int],
    villain_hand: list[int] | None = None,
    board: list[int] | None = None,
    num_villains: int = 1,
    simulations: int = 10000,
) -> dict:
    """
    Estimate hero's equity via Monte Carlo simulation.

    Parameters
    ----------
    hero_hand    : list of 2 treys card ints (hero's hole cards)
    villain_hand : optional list of 2 treys card ints (known villain cards)
    board        : optional list of 0-5 community cards already dealt
    num_villains : number of opponents (ignored if villain_hand given)
    simulations  : number of Monte Carlo iterations

    Returns
    -------
    dict with equity %, win/tie/loss counts, and hand-class distribution
    """
    if board is None:
        board = []

    dead_cards = set(hero_hand + board)
    if villain_hand:
        dead_cards |= set(villain_hand)
        num_villains = 1

    remaining = [c for c in Deck.GetFullDeck() if c not in dead_cards]
    cards_to_deal_board = 5 - len(board)

    wins = 0
    ties = 0
    losses = 0
    hero_hand_classes = Counter()

    for _ in range(simulations):
        random.shuffle(remaining)
        idx = 0

        # Complete the board
        sim_board = board + remaining[idx : idx + cards_to_deal_board]
        idx += cards_to_deal_board

        # Deal villain hands
        v_hands = []
        if villain_hand:
            v_hands.append(villain_hand)
        else:
            for _ in range(num_villains):
                v_hands.append(remaining[idx : idx + 2])
                idx += 2

        hero_score = evaluator.evaluate(sim_board, hero_hand)
        hero_class = evaluator.get_rank_class(hero_score)
        hero_hand_classes[evaluator.class_to_string(hero_class)] += 1

        best_villain = min(evaluator.evaluate(sim_board, vh) for vh in v_hands)

        if hero_score < best_villain:
            wins += 1
        elif hero_score == best_villain:
            ties += 1
        else:
            losses += 1

    total = wins + ties + losses
    equity = (wins + ties * 0.5) / total

    return {
        "equity": round(equity * 100, 2),
        "win_pct": round(wins / total * 100, 2),
        "tie_pct": round(ties / total * 100, 2),
        "loss_pct": round(losses / total * 100, 2),
        "simulations": total,
        "hand_distribution": dict(hero_hand_classes.most_common()),
    }


# ── Outs Calculator ────────────────────────────────────────
def calculate_outs(hero_hand: list[int], board: list[int]) -> dict:
    """
    Given hero's hand and a board (flop or turn), count how many
    unseen cards improve hero's hand rank class.
    """
    if len(board) not in (3, 4):
        raise ValueError("Board must have 3 (flop) or 4 (turn) cards")

    dead = set(hero_hand + board)
    remaining = [c for c in Deck.GetFullDeck() if c not in dead]

    current_score = evaluator.evaluate(board, hero_hand)
    current_class = evaluator.get_rank_class(current_score)

    outs = []
    for card in remaining:
        test_board = board + [card] if len(board) == 4 else board  # turn card
        if len(board) == 3:
            test_board = board + [card]
            # evaluate with 4 cards — need to also simulate river
            # For simplicity: check if adding this card immediately improves
            score = evaluator.evaluate(test_board + [remaining[0] if remaining[0] != card else remaining[1]], hero_hand)
        else:
            score = evaluator.evaluate(board + [card], hero_hand)
        new_class = evaluator.get_rank_class(score)
        if new_class < current_class:  # lower = better in treys
            outs.append(card_str(card))

    return {
        "current_hand": evaluator.class_to_string(current_class),
        "outs_count": len(outs),
        "outs_cards": outs,
        "rule_of_2": round(len(outs) * 2, 1),
        "rule_of_4": round(len(outs) * 4, 1) if len(board) == 3 else None,
    }


# ── Expected Value (EV) Calculator ─────────────────────────
def calculate_ev(
    equity: float,
    pot_size: float,
    bet_to_call: float,
    raise_size: float | None = None,
) -> dict:
    """
    Calculate the Expected Value of calling (and optionally raising).
    equity : hero's equity as a fraction (0-1)
    """
    # EV of calling
    total_pot_if_call = pot_size + bet_to_call
    ev_call = equity * total_pot_if_call - (1 - equity) * bet_to_call

    result = {
        "ev_call": round(ev_call, 2),
        "pot_odds": round(bet_to_call / (pot_size + bet_to_call) * 100, 2),
        "equity_needed": round(bet_to_call / (pot_size + bet_to_call) * 100, 2),
        "decision_call": "CALL ✓" if ev_call > 0 else "FOLD ✗",
    }

    if raise_size is not None:
        total_pot_if_raise = pot_size + raise_size + bet_to_call
        ev_raise = equity * total_pot_if_raise - (1 - equity) * raise_size
        result["ev_raise"] = round(ev_raise, 2)
        result["decision_raise"] = "RAISE ✓" if ev_raise > ev_call and ev_raise > 0 else "DON'T RAISE"

    return result


# ── Pre-flop Hand Rankings (169 starting hands) ────────────
def rank_starting_hands(simulations_per_hand: int = 2000) -> list[dict]:
    """Rank all 169 canonical starting hands by equity vs 1 random villain."""
    canonical = []
    for i, r1 in enumerate(RANKS):
        for j, r2 in enumerate(RANKS):
            if i > j:
                canonical.append(r1 + r2 + "s")  # suited
            elif i < j:
                canonical.append(r2 + r1 + "o")  # offsuit
            elif i == j:
                canonical.append(r1 + r2)         # pair

    results = []
    total = len(canonical)
    for idx, hand_str in enumerate(canonical):
        r1, r2 = hand_str[0], hand_str[1]
        suited = hand_str.endswith("s")
        pair = len(hand_str) == 2

        if pair:
            h = [Card.new(r1 + "s"), Card.new(r1 + "h")]
        elif suited:
            h = [Card.new(r1 + "s"), Card.new(r2 + "s")]
        else:
            h = [Card.new(r1 + "s"), Card.new(r2 + "h")]

        eq = monte_carlo_equity(h, simulations=simulations_per_hand)
        results.append({
            "hand": hand_str,
            "equity": eq["equity"],
            "win_pct": eq["win_pct"],
        })

        if (idx + 1) % 20 == 0:
            print(f"  Ranked {idx+1}/{total} hands...", file=sys.stderr)

    results.sort(key=lambda x: x["equity"], reverse=True)
    for rank, r in enumerate(results, 1):
        r["rank"] = rank
    return results


# ── Scenario Analyzer (for the dashboard) ──────────────────
def analyze_scenario(
    hero_cards: list[str],
    board_cards: list[str] | None = None,
    villain_cards: list[str] | None = None,
    num_villains: int = 1,
    pot_size: float = 100,
    bet_to_call: float = 50,
    simulations: int = 20000,
) -> dict:
    """
    Full analysis: equity + EV + hand distribution.
    Accepts string card names like ['As', 'Kh'].
    """
    hero = [parse_card(c) for c in hero_cards]
    board = [parse_card(c) for c in board_cards] if board_cards else []
    villain = [parse_card(c) for c in villain_cards] if villain_cards else None

    eq = monte_carlo_equity(
        hero, villain_hand=villain, board=board,
        num_villains=num_villains, simulations=simulations,
    )

    ev = calculate_ev(
        equity=eq["equity"] / 100,
        pot_size=pot_size,
        bet_to_call=bet_to_call,
    )

    outs_info = None
    if board and len(board) in (3, 4):
        try:
            outs_info = calculate_outs(hero, board)
        except Exception:
            pass

    return {
        "equity": eq,
        "ev": ev,
        "outs": outs_info,
    }


# ── CLI entry point ────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "analyze":
        # Read JSON from stdin
        data = json.loads(sys.stdin.read())
        result = analyze_scenario(**data)
        print(json.dumps(result))
    elif len(sys.argv) > 1 and sys.argv[1] == "rankings":
        sims = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
        rankings = rank_starting_hands(sims)
        print(json.dumps(rankings))
    else:
        # Demo
        print("=== Poker Analytics Engine Demo ===\n")
        hero = [Card.new("As"), Card.new("Kh")]
        board = [Card.new("Qs"), Card.new("Js"), Card.new("3d")]

        print(f"Hero:  {Card.int_to_pretty_str(hero[0])} {Card.int_to_pretty_str(hero[1])}")
        print(f"Board: {' '.join(Card.int_to_pretty_str(c) for c in board)}")

        eq = monte_carlo_equity(hero, board=board, simulations=20000)
        print(f"\nEquity: {eq['equity']}%")
        print(f"Win: {eq['win_pct']}% | Tie: {eq['tie_pct']}% | Loss: {eq['loss_pct']}%")
        print(f"\nHand distribution:")
        for hand, count in sorted(eq["hand_distribution"].items(), key=lambda x: -x[1]):
            print(f"  {hand}: {count/eq['simulations']*100:.1f}%")

        ev = calculate_ev(eq["equity"]/100, pot_size=200, bet_to_call=100)
        print(f"\nEV(call): ${ev['ev_call']:.2f} → {ev['decision_call']}")
        print(f"Pot odds: {ev['pot_odds']}%")
