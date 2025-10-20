import pygame
import pyperclip
import webbrowser
import time
import pyautogui

pygame.init()

# Initialize joystick with error handling
try:
    pygame.joystick.init()
    if pygame.joystick.get_count() > 0:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()
    else:
        joystick = None
except pygame.error:
    print("Joystick initialization failed")
    joystick = None

# Screen setup
WIDTH, HEIGHT = 800, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Prompt Generator")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (0, 128, 255)
HIGHLIGHT = (255, 0, 0)

# Fonts
font = pygame.font.Font(None, 36)

# Categories and options
categories = {
    "Location": ["forest", "city", "restaurant", "beach", "mountain", "desert", "pyramid", "river"],
    "Character": ["hero", "villain", "superhero", "elf", "wizard", "monster"],
    "Color": ["bright", "dark", "neutral", "neon"],
    "Genre": ["sci-Fi", "fantasy", "mystery", "comedy", "dramatic", "horror", "western"],
    "Tone": ["serious", "humorous", "melancholic", "sad", "pensive"],
    "Style": ["realistic", "cartoon", "abstract", "impressionism", "cubism", "pop art", "renaissance", "surrealism"],
    "Time": ["day", "night", "afternoon", "sunrise", "sunset", "blue hour"]
}

# State tracking
selected_indices = {category: 0 for category in categories}
category_list = list(categories.keys())
selected_category = 0
selecting_continue = False
selected_button = 0  # 0: Copy, 1: Restart

# --- Prompt generation ---
def generate_prompt(choices):
    return (
        f"Make an image at a {choices['Location']}, with a {choices['Character']}, "
        f"using {choices['Color']} colors, {choices['Genre']}, with a {choices['Tone']} tone, "
        f"{choices['Style']}, during {choices['Time']}."
    )

# --- Result screen ---
def draw_result_screen(prompt):
    screen.fill(WHITE)
    y_offset = 100
    max_width = WIDTH - 100

    # Word-wrapped prompt rendering
    words = prompt.split(' ')
    lines, current_line, current_width = [], [], 0
    for word in words:
        word_surface = font.render(word + ' ', True, BLACK)
        if current_width + word_surface.get_width() <= max_width:
            current_line.append(word)
            current_width += word_surface.get_width()
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
            current_width = word_surface.get_width()
    if current_line:
        lines.append(' '.join(current_line))

    # Draw lines
    for line in lines:
        text_surface = font.render(line, True, BLACK)
        screen.blit(text_surface, (WIDTH // 2 - text_surface.get_width() // 2, y_offset))
        y_offset += 40

    # Buttons
    copy_button = pygame.Rect(WIDTH // 2 - 230, y_offset + 50, 230, 50)
    restart_button = pygame.Rect(WIDTH // 2 + 30, y_offset + 50, 200, 50)

    pygame.draw.rect(screen, HIGHLIGHT if selected_button == 0 else BLACK, copy_button)
    copy_text = font.render("Copy to ChatGPT", True, WHITE)
    screen.blit(copy_text, (copy_button.centerx - copy_text.get_width() // 2,
                            copy_button.centery - copy_text.get_height() // 2))

    pygame.draw.rect(screen, HIGHLIGHT if selected_button == 1 else BLACK, restart_button)
    restart_text = font.render("Restart", True, WHITE)
    screen.blit(restart_text, (restart_button.centerx - restart_text.get_width() // 2,
                               restart_button.centery - restart_text.get_height() // 2))

    # Confirmation
    if pyperclip.paste() == prompt:
        confirmation = font.render("Copied!", True, BLACK)
        screen.blit(confirmation, (WIDTH // 2 - confirmation.get_width() // 2, HEIGHT - 100))

    return copy_button, restart_button

# --- Menu screen ---
def draw_menu():
    screen.fill(WHITE)
    y_offset = 50
    x_center = WIDTH // 2
    button_width = 50
    button_height = 40
    rect_width = 200
    rect_height = 50

    for i, category in enumerate(categories.keys()):
        text_surface = font.render(category, True, BLUE if i == selected_category else BLACK)
        screen.blit(text_surface, (x_center - text_surface.get_width() // 2, y_offset))

        left_button = pygame.Rect(x_center - rect_width // 2 - button_width - 10, y_offset + 30, button_width, button_height)
        right_button = pygame.Rect(x_center + rect_width // 2 + 10, y_offset + 30, button_width, button_height)
        option_rect = pygame.Rect(x_center - rect_width // 2, y_offset + 30, rect_width, rect_height)

        pygame.draw.rect(screen, GRAY, option_rect)
        pygame.draw.rect(screen, BLACK, left_button)
        pygame.draw.rect(screen, BLACK, right_button)

        if i == selected_category and not selecting_continue:
            pygame.draw.rect(screen, HIGHLIGHT, option_rect, 3)

        option_text = font.render(categories[category][selected_indices[category]], True, BLACK)
        screen.blit(option_text, (option_rect.centerx - option_text.get_width() // 2,
                                  option_rect.centery - option_text.get_height() // 2))

        left_arrow = font.render("<", True, WHITE)
        screen.blit(left_arrow, (left_button.centerx - left_arrow.get_width() // 2,
                                 left_button.centery - left_arrow.get_height() // 2))

        right_arrow = font.render(">", True, WHITE)
        screen.blit(right_arrow, (right_button.centerx - right_arrow.get_width() // 2,
                                  right_button.centery - right_arrow.get_height() // 2))

        y_offset += 100

    # Continue button
    continue_button = pygame.Rect(x_center - 100, y_offset + 15, 200, 50)
    pygame.draw.rect(screen, HIGHLIGHT if selecting_continue else BLACK, continue_button)
    continue_text = font.render("Continue", True, WHITE)
    screen.blit(continue_text, (continue_button.centerx - continue_text.get_width() // 2,
                                continue_button.centery - continue_text.get_height() // 2))
    return continue_button

# --- Main loop ---
running = True
in_selection_screen = True
prompt = ""

while running:
    screen.fill(WHITE)
    if in_selection_screen:
        continue_button = draw_menu()
    else:
        copy_button, restart_button = draw_result_screen(prompt)
    pygame.display.update()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type in [pygame.JOYHATMOTION, pygame.KEYDOWN]:
            is_key = event.type == pygame.KEYDOWN
            key = event.key if is_key else None
            hat_x, hat_y = (0, 0)
            if not is_key and joystick:
                hat_x, hat_y = joystick.get_hat(0)

            if in_selection_screen:
                if (hat_y == 1 or key == pygame.K_UP):
                    selected_category = (selected_category - 1) % (len(category_list) + 1)
                    selecting_continue = selected_category == len(category_list)
                elif (hat_y == -1 or key == pygame.K_DOWN):
                    selected_category = (selected_category + 1) % (len(category_list) + 1)
                    selecting_continue = selected_category == len(category_list)
                elif (hat_x == -1 or key == pygame.K_LEFT) and not selecting_continue:
                    category = category_list[selected_category]
                    selected_indices[category] = (selected_indices[category] - 1) % len(categories[category])
                elif (hat_x == 1 or key == pygame.K_RIGHT) and not selecting_continue:
                    category = category_list[selected_category]
                    selected_indices[category] = (selected_indices[category] + 1) % len(categories[category])
                elif (key == pygame.K_RETURN or (event.type == pygame.JOYBUTTONDOWN and event.button == 0)) and selecting_continue:
                    choices = {cat: opts[selected_indices[cat]] for cat, opts in categories.items()}
                    prompt = generate_prompt(choices)
                    in_selection_screen = False
            else:
                if (hat_x == -1 or key == pygame.K_LEFT):
                    selected_button = 0
                elif (hat_x == 1 or key == pygame.K_RIGHT):
                    selected_button = 1
                elif (key == pygame.K_RETURN or (event.type == pygame.JOYBUTTONDOWN and event.button == 0)):
                    if selected_button == 0:
                        pyperclip.copy(prompt)
                        webbrowser.open("https://chat.openai.com/chat")
                        time.sleep(7)
                        pyautogui.click(x=700, y=850)  # Adjust based on your screen resolution
                        pyautogui.hotkey("ctrl", "v")
                        pyautogui.press("enter")
                        print("Prompt copied, pasted, and submitted to ChatGPT!")
                    else:
                        selected_indices = {category: 0 for category in categories}
                        selected_category = 0
                        in_selection_screen = True
                        prompt = ""

pygame.quit()
