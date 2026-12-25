from classes.define import RANKS

class Card:
    def __init__(self, rank, suit, colour):
        self.rank = rank
        self.suit = suit
        self.colour = colour
        self.value = RANKS[rank]
    
    def __repr__(self):
        return f"{self.colour} {self.rank} of {self.suit} ({self.value})"