"""Competition scoring; compare local suites at equal Elo by default."""
def elo_delta(own_remaining, enemy_remaining, own_elo=1500, enemy_elo=1500):
    expected = 1 / (1 + 10 ** ((enemy_elo-own_elo)/400))
    if own_remaining == enemy_remaining:
        score, margin = 0.5, 0.5
    else:
        score = 1.0 if own_remaining > enemy_remaining else 0.0
        margin = 1.5 if {own_remaining,enemy_remaining} == {0,2} else 1.0
    return 32*margin*(score-expected)
