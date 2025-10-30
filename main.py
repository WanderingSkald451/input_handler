import sys
import pygame
from datetime import datetime


# initialize pygame
pygame.init()

# Create Window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Input Handler")

# Colours
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

RED = (255, 0, 0)

# List of strokes
# each stroke is a list of points
strokes = []
current_stroke = []

# Current Status
# checks whether mouse is drawing
drawing: bool = False


# Clear Screen
def clear_screen():
    global strokes
    strokes = []
    screen.fill(WHITE)
    pygame.display.flip()


# Save Drawing on file
def save_drawing():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"drawing_{timestamp}.png"
    pygame.image.save(screen, filename)
    print(f"Disegno salvato come {filename}")


# Initialize white screen
clear_screen()

# Main Loop
running = True
while running:
    for event in pygame.event.get():
        # Close Window
        if event.type == pygame.QUIT:
            running = False

        # Start drawing (Click)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            drawing = True
            current_stroke.append(event.pos)

        # Stop drawing (release click)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            drawing = False
            if current_stroke:
                strokes.append(current_stroke) # add the stroke we just made to buffer
                current_stroke = []

        # Mouse tracking
        elif event.type == pygame.MOUSEMOTION and drawing:
            current_stroke.append(event.pos)

        # Buttons pressed
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_c:
                clear_screen()
                print(f"Cleaned Screen!")
            elif event.key == pygame.K_s:
                save_drawing()

        # Draw completed strokes
        screen.fill(WHITE)
        for stroke in strokes:
            if len(stroke) > 1:
                pygame.draw.lines(screen, BLACK, False, stroke, 3)

        # Draw current stroke
        if len(current_stroke) > 1:
            pygame.draw.lines(screen, RED, False, current_stroke, 3)

        pygame.display.flip()

# Close pygame
pygame.quit()
sys.exit()
