import random
from classes.Card import Card
from classes.define import RANKS, SUITS


class DraculaGame():
    def __init__(self):
        self.deck = self.create_deck()
        self.grid = [[None] * 3 for _ in range(3)]  # 3x3 coffin grid
        self.players = ['Player 1', 'Player 2']
        self.scores = {player: 0 for player in self.players}
        self.turn = {self.players[0]: True, self.players[1]: False}
        self.vampire_cards = {player: True for player in self.players}  # Each player gets one Vampire card
        self.current_player = self.players[0]
        
    def create_deck(self):
        deck = [Card(rank, suit, 'RED' if suit in ['HEARTS', 'DIAMONDS'] else 'BLACK')
                for suit in SUITS for rank in RANKS]
        random.shuffle(deck)
        return deck
       
    def deal_initial_cards(self):
        """Each player starts with 4 cards."""
        return [self.deck.pop() for _ in range(4)]
    
    def deal_after_vampire(self):
        """Each player starts with 4 cards."""
        return [self.deck.pop() for _ in range(3)]
    def place_card(self, row, col, card):
        if self.grid[row][col] is None:
            self.grid[row][col] = card
            return True
        return False

    def display_grid(self):
        """Display the 3x3 grid."""
        for row in self.grid:
            print([str(card) if card else 'Empty' for card in row])
        print("\n")

    def switch_turn(self):
        self.current_player = self.players[1] if self.current_player == self.players[0] else self.players[0]
    
    def calculate_score(self, turn):
        """Calculate the highest scoring row (Player 1) or column (Player 2)."""
        def get_suit_count(line):
            """Helper function to check suit multipliers."""
            suits = [card.suit for card in line]
            unique_suits = set(suits)
            colour = [card.colour for card in line]
            unique_colour = set(colour)
            
            
            colval = 1

            if len(unique_colour) == 1:
                colval = 3

            if len(unique_suits) == 1:
                return 5 * colval # All 3 cards same suit → ×5
            elif len(unique_suits) == 2:
                return 2 * colval # Two same suit → ×2
            return 1 * colval # No bonus
        
        def get_line_value(line, is_row=True):
            """Calculate base score for a row or column."""
            # Check if Vampire is in the line
            if any(value == 'Vampire' for value in line):
                return 0
            
            base_score = 0
            for card in line:
                if card.rank == 'J':
                    base_score += 0  # Jack always 0
                elif card.rank == 'Q':
                    base_score += 10 if is_row else 0  # Queen = 10 in row, 0 in column
                elif card.rank == 'K':
                    base_score += 10 if not is_row else 0  # King = 10 in column, 0 in row
                else:
                    base_score += card.value
            
            return base_score * get_suit_count(line)
        
        if turn == True:
            lines = self.grid  # Rows
        else:
            lines = [[self.grid[row][col] for row in range(3)] for col in range(3)]  # Columns
        
        # Get best 3 scores in descending order
        line_scores = sorted([get_line_value(line, turn == True) for line in lines], reverse=True)

        return line_scores if line_scores else 0  # Return highest score

    def play(self, hands):
        """Game loop."""

        self.place_card(1, 1, self.deck.pop() )

        rounds = 1
        while rounds <=8:  # 8 rounds to fill 3x3 grid
            print(f"{self.current_player}'s turn. Hand: {hands[self.current_player]}")
            try:
                row, col = map(int, input("Enter row and column (0-2) to place a card: ").split())
                  # Select a card to play
                print("Select a card from your hand:")
                for i, card in enumerate(hands[self.current_player]):
                    print(f"{i}: {card}")
                card_index = int(input("Enter card index: "))
                
                if self.place_card(row, col, hands[self.current_player][card_index]):
                    hands[self.current_player].pop(card_index)
                    self.display_grid()
                    self.switch_turn()
                    rounds += 1
                else:
                    print("Invalid move, try again.")
            except: 
                print("use a valid number")
    
        print("Calculating scores...") #gets top score, or second or third if top or second equal each other.
        self.scores['Player 1'] = self.calculate_score(self.turn['Player 1'])
        self.scores['Player 2'] = self.calculate_score(self.turn['Player 2'])
        if self.scores['Player 1'][0] == self.scores['Player 2'][0]:
            if self.scores['Player 1'][1] == self.scores['Player 2'][1]:
                    self.scores['Player 1'] = self.scores['Player 1'][2] 
                    self.scores['Player 2'] = self.scores['Player 2'][2]
            else:
                self.scores['Player 1'] = self.scores['Player 1'][2] 
                self.scores['Player 2'] = self.scores['Player 2'][2]
        else:
            self.scores['Player 1'] = self.scores['Player 1'][0]
            self.scores['Player 2'] = self.scores['Player 2'][0]
        print("player 1 score is: ", self.scores['Player 1'], "\nplayer 2 score is: ", self.scores['Player 2'])

    def round(self):
        choice = None
        while choice == None:
            try:
                choice = int(input("Player 1, do you want to score Queen's way (horizontally)(0) or the King's way (vertically)(1)"))
            except:
                print("must be a number")
            if choice == 1:
                self.turn[self.players[0]], self.turn[self.players[1]] = self.turn[self.players[1]], self.turn[self.players[0]]
            elif choice == 0:
                pass
            else: 
                choice = None
                print("Choose a valid number")

        hands = {player: self.deal_initial_cards() for player in self.players}
        hands['Player 1'].append('Vampire')
        hands['Player 2'].append('Vampire')
        for i in range(6):
            if i > 0:
                if any(value != 'Vampire' for value in hands['Player 1']):
                  
                    hands["Player 1"].extend(self.deal_after_vampire())
                else:
                    hands["Player 1"].extend(self.deal_initial_cards())

                if any(value != 'Vampire' for value in hands['Player 2']):
            
                    hands["Player 2"].extend(self.deal_after_vampire())
                else:
                    hands["Player 2"].extend(self.deal_initial_cards())
             
                    
            self.play(hands)
            self.turn[self.players[0]], self.turn[self.players[1]] = self.turn[self.players[1]], self.turn[self.players[0]]
            self.switch_turn()
            self.grid = [[None] * 3 for _ in range(3)]  # 3x3 coffin grid
        if self.scores['Player 1'] > self.scores['Player 2']:
            print("Player 1 wins. player 1 score is: ", self.scores['Player 1'], "\nplayer 2 score is: ", self.scores['Player 2'])
        else: 
            print("Player 2 wins. player 1 score is: ", self.scores['Player 1'], "\nplayer 2 score is: ", self.scores['Player 2'])


