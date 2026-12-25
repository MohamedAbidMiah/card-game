import pygame
from gui import DraculaGame
pygame.init()

WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pygame Menu")

BLACK = (0, 0, 0)
GRAY = (200, 200, 200)


font = pygame.font.Font(None, 36)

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

pvp_button = Button("pvp", WIDTH // 2 - 100, HEIGHT // 2 - 100, 200, 50, action="pvp")
pve_button = Button("pve", WIDTH // 2 - 100, HEIGHT // 2, 200, 50, action="pve")
quit_button = Button("Quit", WIDTH // 2 - 100, HEIGHT // 2 + 100, 200, 50, action="quit")
menu_buttons = [pvp_button, pve_button, quit_button]

def main_menu():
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
                            if button.action == "pvp":
                                pvp_loop()
                                running = False
                            elif button.action == "pve":
                                pve_loop()
                                running = False
                            elif button.action == "quit":
                                running = False

        pygame.display.flip()
    pygame.quit()

def pvp_loop():
    game = DraculaGame()
    game.round()
 
def pve_loop():
    game = DraculaGame()
    game.pve = True #set pve to true.
    game.round()

if __name__ == "__main__":
    main_menu()