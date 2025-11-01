import sys
import math
import pygame
from datetime import datetime
from typing import Tuple


# initialize pygame
pygame.init()

# zoom params
zoom = 1.0  # current zoom level
zoom_step = 1.2  # multiplier per zoom

# Create Window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Input Handler")

# Colours
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# List of strokes
# each stroke is a list of points
strokes = []
current_stroke = []

# Current Status
# checks whether mouse is drawing
drawing: bool = False
colour = BLACK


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


def erase_stroke_at(pos, radius=10):
    global strokes
    x, y = pos
    new_strokes = []
    for stroke in strokes:
        # Check if any point in the stroke is near the click
        if any(math.hypot(px - x, py - y) < radius for (px, py) in stroke["stroke"]):
            continue  # Skip this stroke (erase it)
        new_strokes.append(stroke)
    strokes = new_strokes


# Smoothing function to make strokes more readable
def catmull_rom_spline(points, num_points=30):
    """Generate smooth curve points from a list using Catmull-Rom interpolation."""
    if len(points) < 4:
        return points  # Not enough points for smoothing

    smooth_points = []
    for i in range(1, len(points) - 2):
        p0, p1, p2, p3 = points[i - 1], points[i], points[i + 1], points[i + 2]
        for t in [j / num_points for j in range(num_points)]:
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t**2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t**3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t**2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t**3
            )
            smooth_points.append((x, y))
    return smooth_points

# NOTE:
# if we want to save something better:
# smoothed_strokes = [catmull_rom_spline(s) for s in strokes]


# Initialize white screen
clear_screen()

# Main Loop
running = True
while running:
    for event in pygame.event.get():
        # Close Window
        if event.type == pygame.QUIT:
            running = False

        # Handle resizing
        elif event.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = event.w, event.h
            screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
            screen.fill(WHITE)
            print(f"Resized to {WIDTH}x{HEIGHT}")

        # Start drawing (Click)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            drawing = True
            current_stroke.append(event.pos)

        # Stop drawing (release click)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            drawing = False
            if current_stroke:
                strokes.append({"stroke": current_stroke, "colour": colour}) # add the stroke we just made to buffer
                current_stroke = []

        # Erase mode
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:  # Right-click
            erase_stroke_at(event.pos)

        # Mouse tracking
        elif event.type == pygame.MOUSEMOTION and drawing:
            current_stroke.append(event.pos)

        # Buttons pressed
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_c:
                clear_screen()
                print(f"Cleaned Screen!")
            # ctrl + s
            # elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
            elif event.key == pygame.K_s:
                save_drawing()

            mods = pygame.key.get_mods()

            if event.key == pygame.K_r:
                colour = RED
            elif event.key == pygame.K_u:
                colour = BLUE
            elif event.key == pygame.K_g:
                colour = GREEN
            elif event.key == pygame.K_b:
                colour = BLACK

            # Zoom in
            if event.key in (pygame.K_PLUS, pygame.K_EQUALS) and (mods & pygame.KMOD_CTRL):
                zoom *= zoom_step
                print(f"Zoomed in: {zoom:.2f}x")
                strokes = [{"stroke": [(x * zoom_step, y * zoom_step) for (x, y) in stroke["stroke"]],
                            "colour": stroke["colour"]} for stroke in strokes]
                WIDTH = int(WIDTH * zoom_step)
                HEIGHT = int(HEIGHT * zoom_step)
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                screen.fill(WHITE)

            # Zoom out
            elif event.key == pygame.K_MINUS and (mods & pygame.KMOD_CTRL):
                zoom /= zoom_step
                print(f"Zoomed out: {zoom:.2f}x")
                strokes = [{"stroke": [(x / zoom_step, y / zoom_step) for (x, y) in stroke["stroke"]],
                            "colour": stroke["colour"]} for stroke in strokes]
                WIDTH = int(WIDTH / zoom_step)
                HEIGHT = int(HEIGHT / zoom_step)
                screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                screen.fill(WHITE)

        # Draw completed strokes
        screen.fill(WHITE)
        for stroke in strokes:
            if len(stroke["stroke"]) > 1:
                # OLD: connects dots directly
                # pygame.draw.lines(screen, BLACK, False, stroke, 3)
                # NEW: uses smoothing function
                if len(stroke["stroke"]) > 3:
                    smooth_stroke = catmull_rom_spline(stroke["stroke"])
                    # pygame.draw.lines(screen, BLACK, False, smooth_stroke, 3)
                    # ANTI-ALIASING
                    pygame.draw.aalines(screen, stroke["colour"], False, smooth_stroke)
                elif len(stroke["stroke"]) > 1:
                    # pygame.draw.lines(screen, BLACK, False, stroke, 3)
                    # ANTI-ALIASING
                    pygame.draw.aalines(screen, stroke["colour"], False, stroke["stroke"])

        # Draw current stroke
        if len(current_stroke) > 1:
            # OLD: connects dots directly
            # pygame.draw.lines(screen, RED, False, current_stroke, 3)
            # NEW: uses smoothing function
            if len(current_stroke) > 3:
                smooth_stroke = catmull_rom_spline(current_stroke)
                pygame.draw.lines(screen, colour, False, smooth_stroke, 2)
            elif len(current_stroke) > 1:
                pygame.draw.lines(screen, colour, False, current_stroke, 2)

        pygame.display.flip()

# Close pygame
pygame.quit()
sys.exit()
