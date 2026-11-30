"""Documented competition Elo update; not a replacement for platform results."""

def delta(own_remaining,enemy_remaining,own_elo=1500,enemy_elo=1500):
    if any(type(x)is not int or not 0<=x<=2 for x in (own_remaining,enemy_remaining)):
        raise ValueError('Remaining aircraft must be integers in [0, 2]')
    expected=1/(1+10**((enemy_elo-own_elo)/400))
    if own_remaining==enemy_remaining:score,margin=.5,.5
    else:
        score=1 if own_remaining>enemy_remaining else 0
        margin=1.5 if {own_remaining,enemy_remaining}=={0,2}else 1
    return 32*margin*(score-expected)
