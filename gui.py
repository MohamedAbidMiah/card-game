import pygame
import random
from classes.Card import Card
from classes.define import RANKS, SUITS

# Pygame setup
pygame.init()
WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dracula Game")
font = pygame.font.Font(None, 36)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)

# Card dimensions
CARD_WIDTH, CARD_HEIGHT = 80, 120
GRID_START_X, GRID_START_Y = 50, 50
GRID_CELL_SIZE = 140

# Load card images
card_images = {}
for suit in SUITS:
    for rank in RANKS:
        filename = f"cards/{rank.lower()}_of_{suit.lower()}.svg"
        try:
            card_images[(rank, suit)] = pygame.transform.scale(pygame.image.load(filename), (CARD_WIDTH, CARD_HEIGHT))
        except pygame.error:
            print(f"Error loading image: {filename}")
            card_images[(rank, suit)] = None  # Place holder.
try:
    red_vampire_image = pygame.transform.scale(pygame.image.load("cards/r_of_vampire.svg"), (CARD_WIDTH, CARD_HEIGHT))
except pygame.error:
    print("error loading red vampire image")
    red_vampire_image = None

try:
    black_vampire_image = pygame.transform.scale(pygame.image.load("cards/b_of_vampire.svg"), (CARD_WIDTH, CARD_HEIGHT))
except pygame.error:
    print("error loading black vampire image")
    black_vampire_image = None

class Button:
    def __init__(self, text, x, y, width, height, action=None):
        self.text = text
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.action = action
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, surface):
        pygame.draw.rect(surface, GRAY, self.rect)
        text_surface = font.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
    

class DraculaGame():
    def __init__(self):
        self.deck = self.create_deck()
        self.grid = [[None] * 3 for _ in range(3)]  # 3x3 coffin grid
        self.players = ['Player 1', 'Player 2']
        self.scores = {player: 0 for player in self.players}
        self.turn = {self.players[0]: True, self.players[1]: False}
        self.vampire_cards = {player: True for player in self.players}  # Each player gets one Vampire card
        self.current_player = self.players[0]
        self.selected_card = None
        self.selected_card_index = None
        self.game_over = False
        self.drag_pos = None
        self.pve = False

    def create_deck(self):
        deck = [Card(rank, suit, 'RED' if suit in ['HEARTS', 'DIAMONDS'] else 'BLACK')
                for suit in SUITS for rank in RANKS]
        random.shuffle(deck)
        return deck
    
    def deal_initial_cards(self):
        return [self.deck.pop() for _ in range(4)]

    def deal_after_vampire(self):
        return [self.deck.pop() for _ in range(3)]

    def place_card(self, row, col, card):
        if self.grid[row][col] is None:
            self.grid[row][col] = card
            return True
        return False

    def display_grid(self):
        for row in range(3):
            for col in range(3):
                card = self.grid[row][col]
                x = GRID_START_X + col * GRID_CELL_SIZE
                y = GRID_START_Y + row * GRID_CELL_SIZE
                pygame.draw.rect(screen, GRAY, (x, y, GRID_CELL_SIZE, GRID_CELL_SIZE), 1)
                if card:
                    if isinstance(card, Card): # Check if it is a card object
                        img = card_images.get((card.rank, card.suit))
                        if img:
                            screen.blit(img, (x + 10, y + 10))
                        else:
                            pygame.draw.rect(screen, BLACK, (x + 10, y + 10, CARD_WIDTH - 20, CARD_HEIGHT - 20))
                    else: # if it is a string
                        if card == "r_of_vampire" and red_vampire_image:
                            screen.blit(red_vampire_image, (x+10,y+10))
                        elif card == "black_of_vampire" and black_vampire_image:
                            screen.blit(black_vampire_image, (x+10,y+10))
                        else:
                            text = font.render(str(card), True, BLACK)
                            screen.blit(text, (x+10,y+10))

    def switch_turn(self):
        self.current_player = self.players[1] if self.current_player == self.players[0] else self.players[0]

    def calculate_score(self, turn):
        def get_suit_count(line):
            suits = [card.suit for card in line]
            unique_suits = set(suits)
            colour = [card.colour for card in line]
            unique_colour = set(colour)
            colval = 1
            if len(unique_colour) == 1:
                colval = 3
            if len(unique_suits) == 1:
                return 5 * colval
            elif len(unique_suits) == 2:
                return 2 * colval
            return 1 * colval

        def get_line_value(line, is_row=True):
            if any(value == 'r_of_vampire' or value == 'black_of_vampire' for value in line):
                return 0
            base_score = 0
            for card in line:
                if card.rank == 'J':
                    base_score += 0
                elif card.rank == 'Q':
                    base_score += 10 if is_row else 0
                elif card.rank == 'K':
                    base_score += 10 if not is_row else 0
                else:
                    base_score += card.value
            return base_score * get_suit_count(line)

        if turn == True:
            lines = self.grid
        else:
            lines = [[self.grid[row][col] for row in range(3)] for col in range(3)]

        line_scores = sorted([get_line_value(line, turn == True) for line in lines], reverse=True)
        return line_scores if line_scores else 0

    def ai_move(self, hands):
        possible_moves = []
        for card_index, card in enumerate(hands[self.current_player]):
            for row in range(3):
                for col in range(3):
                    if self.grid[row][col] is None:
                        possible_moves.append((card_index, row, col))

        if possible_moves:
            card_index, row, col = random.choice(possible_moves)
            self.place_card(row, col, hands[self.current_player][card_index])
            hands[self.current_player].pop(card_index)
            self.switch_turn()
            return True
        return False

    def play_round(self, hands):
        self.place_card(1, 1, self.deck.pop())
        rounds = 1
        while rounds <= 8:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    if self.selected_card is None:
                        for i, card in enumerate(hands[self.current_player]):
                            card_x = 400 + i * CARD_WIDTH
                            card_y = 500
                            if card_x < mouse_x < card_x + CARD_WIDTH and card_y < mouse_y < card_y + CARD_HEIGHT:
                                self.selected_card = hands[self.current_player][i]
                                self.selected_card_index = i
                                self.card_offset_x = mouse_x - card_x
                                self.card_offset_y = mouse_y - card_y
                                break
                if event.type == pygame.MOUSEBUTTONUP:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    for row in range(3):
                        for col in range(3):
                            x = GRID_START_X + col * GRID_CELL_SIZE
                            y = GRID_START_Y + row * GRID_CELL_SIZE
                            if x < mouse_x < x + GRID_CELL_SIZE and y < mouse_y < y + GRID_CELL_SIZE and self.selected_card != None:
                                if self.place_card(row, col, self.selected_card):
                                    hands[self.current_player].pop(self.selected_card_index)
                                    self.selected_card = None
                                    self.selected_card_index = None
                                    self.switch_turn()
                                    rounds += 1
                                else:
                                    print("Invalid move, try again.")
                                break
                                
                       
                if pygame.mouse.get_pressed()[0] and self.selected_card:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    self.drag_pos = (mouse_x - self.card_offset_x, mouse_y - self.card_offset_y)
                else:
                    self.selected_card = None
                    self.selected_card_index = None

            screen.fill(WHITE)
            text = font.render(f"{self.current_player}'s turn.", True, BLACK)
            screen.blit(text, (10, 10))
            self.display_grid()
            self.display_hands(hands)
            if self.selected_card and self.drag_pos:
                if isinstance(self.selected_card, Card):
                    img = card_images.get((self.selected_card.rank, self.selected_card.suit))
                    if img:
                        screen.blit(img, self.drag_pos)
                    else:
                        pygame.draw.rect(screen, BLACK, (self.drag_pos[0] + 10, self.drag_pos[1] + 10, CARD_WIDTH - 20, CARD_HEIGHT - 20))
                else:
                    if self.selected_card == "r_of_vampire" and red_vampire_image:
                        screen.blit(red_vampire_image, self.drag_pos)
                    elif self.selected_card == "black_of_vampire" and black_vampire_image:
                        screen.blit(black_vampire_image, self.drag_pos)
                    else:
                        text = font.render(str(self.selected_card), True, BLACK)
                        screen.blit(text, self.drag_pos)
            
            if self.pve and self.current_player == 'Player 2':
                if self.ai_move(hands):
                    rounds +=1

            pygame.display.flip()
            

        self.calculate_final_scores()
        screen.fill(WHITE)
        text = font.render(f"Player 1 score is: {self.scores['Player 1']}, Player 2 score is: {self.scores['Player 2']}", True, BLACK)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - text.get_height() // 2))
        pygame.display.flip()
        pygame.time.wait(3000)
        self.game_over = True

    def display_hands(self, hands):
        for i, card in enumerate(hands[self.current_player]):
            x = 400 + i * CARD_WIDTH
            y = 500
            if self.selected_card and self.selected_card == card:
                continue;
            pygame.draw.rect(screen, GRAY, (x, y, CARD_WIDTH, CARD_HEIGHT), 1)
            if isinstance(card, Card):
                img = card_images.get((card.rank, card.suit))
                if img:
                    screen.blit(img, (x, y))
                else:
                    pygame.draw.rect(screen, BLACK, (x + 10, y + 10, CARD_WIDTH - 20, CARD_HEIGHT - 20))
            else:
                if card == "r_of_vampire" and red_vampire_image:
                    screen.blit(red_vampire_image, (x, y))
                elif card == "black_of_vampire" and black_vampire_image:
                    screen.blit(black_vampire_image, (x, y))
                else:
                    text = font.render(str(card), True, BLACK)
                    screen.blit(text, (x + 10, y + 10))

    def calculate_final_scores(self):
        player1_score = self.calculate_score(self.turn['Player 1'])
        player2_score = self.calculate_score(self.turn['Player 2'])
        if player1_score[0] == player2_score[0]:
            if player1_score[1] == player2_score[1]:
                self.scores['Player 1'] += player1_score[2]
                self.scores['Player 2'] += player2_score[2]
            else:
                self.scores['Player 1'] += player1_score[1]
                self.scores['Player 2'] += player2_score[1]
        else:
            self.scores['Player 1'] += player1_score[0]
            self.scores['Player 2'] += player2_score[0]

    def round(self):
        hands = {player: self.deal_initial_cards() for player in self.players}
        hands['Player 1'].append('r_of_vampire')
        hands['Player 2'].append('black_of_vampire')
        pvp_button = Button("Queen's way (horizontally)", WIDTH // 2 - 200, HEIGHT // 2 - 100, 400, 50, action="horrizontal")
        pve_button = Button("King's way (vertically)", WIDTH // 2 - 200, HEIGHT // 2, 400, 50, action="vertical")
        menu_buttons = [pvp_button, pve_button]

        running = True
        while running:
            screen.fill(BLACK)
            for button in menu_buttons:
                button.draw(screen)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  
                        for button in menu_buttons:
                            if button.is_clicked(event.pos):
                                if button.action == "horrizontal":
                                    self.turn[self.players[0]], self.turn[self.players[1]] = self.turn[self.players[1]], self.turn[self.players[0]]
                                    running = False
                                elif button.action == "vertical":
                                    running = False

            pygame.display.flip()

        for i in range(6):
            if i > 0:
                if any(value != 'r_of_vampire' for value in hands['Player 1']):
                    hands["Player 1"].extend(self.deal_after_vampire())
                else:
                    hands["Player 1"].extend(self.deal_initial_cards())

                if any(value != 'black_of_vampire' for value in hands['Player 2']):
                    hands["Player 2"].extend(self.deal_after_vampire())
                else:
                    hands["Player 2"].extend(self.deal_initial_cards())

            self.play_round(hands)
            self.turn[self.players[0]], self.turn[self.players[1]] = self.turn[self.players[1]], self.turn[self.players[0]]
            self.switch_turn()
            self.grid = [[None] * 3 for _ in range(3)]

        screen.fill(WHITE)
        if self.scores['Player 1'] > self.scores['Player 2']:
            text = font.render(f"Player 1 wins. Player 1: {self.scores['Player 1']}, Player 2: {self.scores['Player 2']}", True, BLACK)
        else:
            text = font.render(f"Player 2 wins. Player 1: {self.scores['Player 1']}, Player 2: {self.scores['Player 2']}", True, BLACK)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - text.get_height() // 2))
        pygame.display.flip()
        pygame.time.wait(3000)
