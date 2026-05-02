import pygame

pygame.init()
screen = pygame.display.set_mode((1280, 800))
pygame.display.set_caption("Jeu de Dames")
clock = pygame.time.Clock()
running = True

# plateau param
left = 40
top = 40
width = 70
height = 70
board_width = 10
board_height = 10
a = min(width, height)
DEPTH = 4

# couleurs
noir = [0, 0, 0]
white = [255, 255, 255]

class piece:
    def __init__(self, x_, y_, color_):
        self.x = x_
        self.y = y_
        self.color = color_
        self.dame = False


class plateau:
    def __init__(self):
        self.board = [[0 for _ in range(board_width)] for _ in range(board_height)]

    def create_game(self):
        self.board = [[0 for _ in range(board_width)] for _ in range(board_height)]
        for x in range(3):
            offset_1 = 1
            offset_2 = 0
            if x % 2 != 0:
                offset_1 = 0
                offset_2 = 1
            for y in range(0, 10, 2):
                self.board[x][y + offset_1] = piece(x, y + offset_1, noir)
                self.board[x + 7][y + offset_2] = piece(x + 7, y + offset_2, white)

    def is_in_border(self, x, y):
        return 0 <= x < board_height and 0 <= y < board_width

    def promotable(self, x, y):
        p = self.board[x][y]
        if not p:
            return
        if p.color == white and x == 0:
            p.dame = True
        if p.color == noir and x == 9:
            p.dame = True

    def there_is_pion(self, x, y):
        return self.board[x][y] != 0

    def capture(self, x, y):
        p = self.board[x][y]
        color = p.color
        results = []
        if p.dame:
            return []
        directions = []
        if color == noir:
            directions += [(1, -1), (1, 1)]
        if color == white:
            directions += [(-1, -1), (-1, 1)]
        for dx, dy in directions:
            mid_x = x + dx
            mid_y = y + dy
            end_x = x + 2*dx
            end_y = y + 2*dy
            if not self.is_in_border(end_x, end_y):
                continue
            if self.there_is_pion(mid_x, mid_y):
                mid_piece = self.board[mid_x][mid_y]
                if mid_piece.color != color and not self.there_is_pion(end_x, end_y):
                    captured = self.board[mid_x][mid_y]
                    self.board[x][y] = 0
                    self.board[mid_x][mid_y] = 0
                    self.board[end_x][end_y] = p
                    sub = self.capture(end_x, end_y)
                    if sub:
                        for path in sub:
                            results.append([(end_x, end_y)] + path)
                    else:
                        results.append([(end_x, end_y)])
                    self.board[x][y] = p
                    self.board[mid_x][mid_y] = captured
                    self.board[end_x][end_y] = 0
        return results

    def capture_dame(self, x, y, already_captured=None):
        if already_captured is None:
            already_captured = set()
        if not self.there_is_pion(x, y):
            return []
        p = self.board[x][y]
        color = p.color
        results = []
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dx, dy in directions:
            dist = 1
            while True:
                mid_x = x + dist * dx
                mid_y = y + dist * dy
                if not self.is_in_border(mid_x, mid_y):
                    break
                if self.there_is_pion(mid_x, mid_y):
                    mid_piece = self.board[mid_x][mid_y]
                    if mid_piece.color == color:
                        break
                    if (mid_x, mid_y) in already_captured:
                        break
                    land = 1
                    while True:
                        end_x = mid_x + land * dx
                        end_y = mid_y + land * dy
                        if not self.is_in_border(end_x, end_y):
                            break
                        if self.there_is_pion(end_x, end_y) and (end_x, end_y) not in already_captured:
                            break
                        captured = self.board[mid_x][mid_y]
                        self.board[x][y] = 0
                        self.board[mid_x][mid_y] = 0
                        self.board[end_x][end_y] = p
                        new_captured = already_captured | {(mid_x, mid_y)}
                        sub = self.capture_dame(end_x, end_y, new_captured)
                        if sub:
                            for path in sub:
                                results.append([(end_x, end_y)] + path)
                        else:
                            results.append([(end_x, end_y)])
                        self.board[x][y] = p
                        self.board[mid_x][mid_y] = captured
                        self.board[end_x][end_y] = 0
                        land += 1
                    break
                dist += 1
        return results

    def move(self, x, y):
        liste_mvt = []
        if not self.there_is_pion(x, y):
            return liste_mvt
        p = self.board[x][y]
        if p.dame:
            return []
        color = p.color
        directions = []
        if color == noir:
            directions += [(1, -1), (1, 1)]
        if color == white:
            directions += [(-1, -1), (-1, 1)]
        for dx, dy in directions:
            nx = x + dx
            ny = y + dy
            if self.is_in_border(nx, ny) and not self.there_is_pion(nx, ny):
                liste_mvt.append((nx, ny))
        return liste_mvt

    def move_dame(self, x, y):
        liste_mvt = []
        if not self.there_is_pion(x, y):
            return liste_mvt
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            while self.is_in_border(nx, ny) and not self.there_is_pion(nx, ny):
                liste_mvt.append((nx, ny))
                nx += dx
                ny += dy
        return liste_mvt

    def get_all_mvt(self, x, y):
        if not self.there_is_pion(x, y):
            return [], []
        p = self.board[x][y]
        if p.dame:
            cap = self.capture_dame(x, y)
            mvt = self.move_dame(x, y) if not cap else []
        else:
            cap = self.capture(x, y)
            mvt = self.move(x, y) if not cap else []
        return cap, mvt

    def apply_move(self, x, y, nx, ny):
        p = self.board[x][y]
        self.board[x][y] = 0
        self.board[nx][ny] = p
        p.x = nx
        p.y = ny
        dx = 1 if nx > x else -1
        dy = 1 if ny > y else -1
        cx, cy = x + dx, y + dy
        capture_faite = False
        while (cx, cy) != (nx, ny):
            if self.there_is_pion(cx, cy) and self.board[cx][cy].color != p.color:
                self.board[cx][cy] = 0
                capture_faite = True
            cx += dx
            cy += dy
        self.promotable(nx, ny)
        return capture_faite

    def has_any_move(self, color):
        for x in range(board_height):
            for y in range(board_width):
                if self.there_is_pion(x, y) and self.board[x][y].color == color:
                    cap, mvt = self.get_all_mvt(x, y)
                    if cap or mvt:
                        return True
        return False

    def must_capture(self, color):
        for x in range(board_height):
            for y in range(board_width):
                if self.there_is_pion(x, y) and self.board[x][y].color == color:
                    cap, _ = self.get_all_mvt(x, y)
                    if cap:
                        return True
        return False

    def clone(self):
        new_p = plateau()
        for x in range(board_height):
            for y in range(board_width):
                p = self.board[x][y]
                if p != 0:
                    np_ = piece(p.x, p.y, p.color[:])
                    np_.dame = p.dame
                    new_p.board[x][y] = np_
        return new_p

    def evaluate(self):
        score = 0
        for x in range(board_height):
            for y in range(board_width):
                p = self.board[x][y]
                if p != 0:
                    val = 3 if p.dame else 1
                    if p.color == white:
                        score += val
                    else:
                        score -= val
        return score

    def get_all_moves_for_color(self, color):
        captures = []
        moves = []
        for x in range(board_height):
            for y in range(board_width):
                if self.there_is_pion(x, y) and self.board[x][y].color == color:
                    caps, mvts = self.get_all_mvt(x, y)
                    for path in caps:
                        captures.append((x, y, path))
                    for dest in mvts:
                        moves.append((x, y, [dest]))
        return captures if captures else moves

    def minimax(self, depth, alpha, beta, maximizing):
        color = white if maximizing else noir
        if depth == 0 or not self.has_any_move(color):
            return self.evaluate(), None
        best_move = None
        if maximizing:
            best_score = float('-inf')
            for (x, y, path) in self.get_all_moves_for_color(white):
                clone = self.clone()
                cx, cy = x, y
                for step in path:
                    clone.apply_move(cx, cy, step[0], step[1])
                    cx, cy = step[0], step[1]
                score, _ = clone.minimax(depth - 1, alpha, beta, False)
                if score > best_score:
                    best_score = score
                    best_move = (x, y, path)
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
            return best_score, best_move
        else:
            best_score = float('inf')
            for (x, y, path) in self.get_all_moves_for_color(noir):
                clone = self.clone()
                cx, cy = x, y
                for step in path:
                    clone.apply_move(cx, cy, step[0], step[1])
                    cx, cy = step[0], step[1]
                score, _ = clone.minimax(depth - 1, alpha, beta, True)
                if score < best_score:
                    best_score = score
                    best_move = (x, y, path)
                beta = min(beta, best_score)
                if beta <= alpha:
                    break
            return best_score, best_move

    def count_pieces(self):
        nb, nw = 0, 0
        for x in range(board_height):
            for y in range(board_width):
                p = self.board[x][y]
                if p != 0:
                    if p.color == noir:
                        nb += 1
                    else:
                        nw += 1
        return nb, nw

    def is_draw(self, no_capture_count):
        if not self.has_any_move(noir) and not self.has_any_move(white):
            return True
        if no_capture_count >= 50:
            return True
        # Compte les pièces
        pieces_noir  = [(x, y) for x in range(board_height) for y in range(board_width)
                        if self.board[x][y] != 0 and self.board[x][y].color == noir]
        pieces_white = [(x, y) for x in range(board_height) for y in range(board_width)
                        if self.board[x][y] != 0 and self.board[x][y].color == white]
        # 1 dame vs 1 dame
        if (len(pieces_noir) == 1 and len(pieces_white) == 1
                and self.board[pieces_noir[0][0]][pieces_noir[0][1]].dame
                and self.board[pieces_white[0][0]][pieces_white[0][1]].dame):
            return True
        return False

obj = plateau()
obj.create_game()

tour = noir
selected = None
valid_caps = []
valid_mvts = []
chain_piece = None
game_over = False
winner = None
joueur_color = noir
last_ia_move = None
no_capture_count = 0
tour_num = 0
font = pygame.font.SysFont(None, 48)
font_small = pygame.font.SysFont(None, 32)
font_tiny = pygame.font.SysFont(None, 26)

# UI
slider_x = left + board_width * width + 20
slider_y = 200
slider_w = 200
slider_h = 10
slider_dragging = False
depth_min, depth_max = 1, 8

button_reset      = pygame.Rect(left + board_width * width + 20, 280, 160, 40)
button_play_noir  = pygame.Rect(left + board_width * width + 20, 380, 160, 40)
button_play_white = pygame.Rect(left + board_width * width + 20, 430, 160, 40)
button_ia_vs_ia = pygame.Rect(left + board_width * width + 20, 480, 160, 40)

def animate_move(x, y, nx, ny):
    p = obj.board[x][y]
    if not p:
        return
    start_px = left + y * width + width // 2
    start_py = top + x * height + height // 2
    end_px   = left + ny * width + width // 2
    end_py   = top + nx * height + height // 2
    draw_color = (30, 30, 30) if p.color == noir else (240, 240, 240)
    r = a // 2 - 4
    frames = 20
    jump_height = 40
    for i in range(frames + 1):
        t = i / frames
        cur_px = int(start_px + (end_px - start_px) * t)
        cur_py = int(start_py + (end_py - start_py) * t)
        arc = int(jump_height * 4 * t * (1 - t))
        cur_py -= arc
        draw_board()
        pygame.draw.circle(screen, draw_color, (cur_px, cur_py), r)
        pygame.draw.circle(screen, (0, 0, 0), (cur_px, cur_py), r, 2)
        if p.dame:
            pygame.draw.circle(screen, (255, 215, 0), (cur_px, cur_py), r // 2)
        pygame.display.flip()
        clock.tick(60)


def pixel_to_board(px, py):
    col = (px - left) // width
    row = (py - top) // height
    return row, col


def draw_board():
    screen.fill((50, 30, 10))

    for x in range(board_height):
        for y in range(board_width):
            color = (245, 222, 179) if (x + y) % 2 == 0 else (139, 69, 19)
            pygame.draw.rect(screen, color, [left + y * width, top + x * height, width, height])

    if last_ia_move:
        (sx, sy), (ex, ey) = last_ia_move
        s = pygame.Surface((width, height), pygame.SRCALPHA)
        s.fill((100, 180, 255, 80))
        screen.blit(s, (left + sy * width, top + sx * height))
        screen.blit(s, (left + ey * width, top + ex * height))

    if selected:
        sx, sy = selected
        pygame.draw.rect(screen, [255, 255, 0],
                         [left + sy * width, top + sx * height, width, height], 4)

    for path in valid_caps:
        tx, ty = path[0]
        pygame.draw.rect(screen, [255, 80, 80],
                         [left + ty * width, top + tx * height, width, height])

    for (tx, ty) in valid_mvts:
        pygame.draw.rect(screen, [80, 200, 80],
                         [left + ty * width, top + tx * height, width, height])

    if not mode_ia_vs_ia and not game_over and tour == joueur_color:
        for x in range(board_height):
            for y in range(board_width):
                if obj.there_is_pion(x, y) and obj.board[x][y].color == joueur_color:
                    caps, _ = obj.get_all_mvt(x, y)
                    if caps:
                        s = pygame.Surface((width, height), pygame.SRCALPHA)
                        s.fill((255, 50, 50, 80))
                        screen.blit(s, (left + y * width, top + x * height))
    for x in range(board_height):
        for y in range(board_width):
            p = obj.board[x][y]
            if p != 0:
                cx = left + y * width + width // 2
                cy = top + x * height + height // 2
                r = a // 2 - 4
                draw_color = (30, 30, 30) if p.color == noir else (240, 240, 240)
                pygame.draw.circle(screen, draw_color, [cx, cy], r)
                pygame.draw.circle(screen, [50, 50, 50], [cx, cy], r, 2)
                if p.dame:
                    pygame.draw.circle(screen, [255, 215, 0], [cx, cy], r // 2)
                    pygame.draw.circle(screen, [184, 134, 11], [cx, cy], r // 2, 2)

    pygame.draw.rect(screen, noir, [left, top, board_width * width, board_height * height], 2)

    px = left + board_width * width + 20

    if joueur_color == noir:
        joueur_label = "Noir"
        ia_label = "Blanc"
    else:
        joueur_label = "Blanc"
        ia_label = "Noir"
    tour_str = f"Tour : {joueur_label} (vous)" if tour == joueur_color else f"Tour : {ia_label} (IA)"
    screen.blit(font_small.render(tour_str, True, (245, 222, 179)), (px, top))

    nb_noir, nb_white = obj.count_pieces()
    screen.blit(font_tiny.render(f"● Noir  : {nb_noir}",  True, (180, 180, 180)), (px, top + 36))
    screen.blit(font_tiny.render(f"○ Blanc : {nb_white}", True, (180, 180, 180)), (px, top + 58))

    depth_ratio = (DEPTH - depth_min) / (depth_max - depth_min)
    slider_fill = int(depth_ratio * slider_w)
    screen.blit(font_small.render(f"Difficulté : {DEPTH}", True, (245, 222, 179)), (px, slider_y - 30))
    pygame.draw.rect(screen, (180, 140, 80), (slider_x, slider_y, slider_w, slider_h), border_radius=5)
    pygame.draw.rect(screen, (139, 69, 19), (slider_x, slider_y, slider_fill, slider_h), border_radius=5)
    knob_x = slider_x + slider_fill
    pygame.draw.circle(screen, (245, 222, 179), (knob_x, slider_y + slider_h // 2), 10)
    pygame.draw.circle(screen, (139, 69, 19), (knob_x, slider_y + slider_h // 2), 10, 2)

    pygame.draw.rect(screen, (139, 69, 19), button_reset, border_radius=8)
    pygame.draw.rect(screen, (245, 222, 179), button_reset, 2, border_radius=8)
    screen.blit(font_small.render("Rejouer", True, (245, 222, 179)),
                (button_reset.x + 30, button_reset.y + 8))

    screen.blit(font_small.render("Jouer avec :", True, (245, 222, 179)), (px, 350))
    col_n = (200, 160, 80) if joueur_color == noir else (139, 69, 19)
    pygame.draw.rect(screen, col_n, button_play_noir, border_radius=8)
    pygame.draw.rect(screen, (245, 222, 179), button_play_noir, 2, border_radius=8)
    screen.blit(font_small.render("Noir",  True, (245, 222, 179)),
                (button_play_noir.x + 45, button_play_noir.y + 8))
    col_w = (200, 160, 80) if joueur_color == white else (139, 69, 19)
    pygame.draw.rect(screen, col_w, button_play_white, border_radius=8)
    pygame.draw.rect(screen, (245, 222, 179), button_play_white, 2, border_radius=8)
    screen.blit(font_small.render("Blanc", True, (245, 222, 179)),
                (button_play_white.x + 40, button_play_white.y + 8))

    # Compteur coups sans capture
    screen.blit(font_tiny.render(f"Coups sans capture : {no_capture_count}/50", True, (150, 150, 150)),
                (px, 130))
    pygame.draw.rect(screen, (60, 100, 60), button_ia_vs_ia, border_radius=8)
    pygame.draw.rect(screen, (245, 222, 179), button_ia_vs_ia, 2, border_radius=8)
    screen.blit(font_small.render("IA vs IA", True, (245, 222, 179)), (button_ia_vs_ia.x + 28, button_ia_vs_ia.y + 8))

    if game_over:
        if winner is None:
            msg = "Match nul !"
            col = (200, 200, 80)
        elif winner == joueur_color:
            msg = "Vous avez gagné !"
            col = (80, 220, 80)
        else:
            msg = "L'IA a gagné !"
            col = (220, 80, 80)
        screen.blit(font.render(msg, True, col), (px - 470, 373))
    pygame.display.flip()


def ia_joue():
    global last_ia_move, no_capture_count, tour_num

    ia_maximise = (joueur_color == noir)

    _, best = obj.minimax(DEPTH, float('-inf'), float('+inf'), ia_maximise)

    if best:
        bx, by, bpath = best
        last_ia_move = ((bx, by), (bpath[-1][0], bpath[-1][1]))
        cx, cy = bx, by
        for step in bpath:
            animate_move(cx, cy, step[0], step[1])
            cap = obj.apply_move(cx, cy, step[0], step[1])
            no_capture_count = 0 if cap else no_capture_count + 1
            cx, cy = step[0], step[1]

    tour_num += 1

mode_ia_vs_ia = False
ia_vs_ia_current_color = noir

def reset_game():
    global tour, selected, valid_caps, valid_mvts, chain_piece, game_over, winner, last_ia_move, no_capture_count, mode_ia_vs_ia
    obj.create_game()
    tour = noir
    selected = None
    valid_caps = []
    valid_mvts = []
    chain_piece = None
    game_over = False
    winner = None
    last_ia_move = None
    no_capture_count = 0
    mode_ia_vs_ia = False


def fin_tour_joueur():
    global tour, game_over, winner
    ia_color = white if joueur_color == noir else noir

    if obj.is_draw(no_capture_count):
        game_over = True
        winner = None
        return
    if not obj.has_any_move(ia_color):
        game_over = True
        winner = joueur_color
        return

    tour = ia_color
    draw_board()
    ia_joue()
    tour = joueur_color

    if obj.is_draw(no_capture_count):
        game_over = True
        winner = None
        return
    if not obj.has_any_move(joueur_color):
        game_over = True
        winner = ia_color



def ia_vs_ia_step():
    global game_over, winner, no_capture_count, tour_num, ia_vs_ia_current_color, mode_ia_vs_ia

    depth = DEPTH
    maximizing = (ia_vs_ia_current_color == white)
    _, best = obj.minimax(depth, float('-inf'), float('+inf'), maximizing)

    if not best:
        game_over = True
        winner = None
        mode_ia_vs_ia = False
        return

    bx, by, bpath = best
    cx, cy = bx, by
    for step in bpath:
        animate_move(cx, cy, step[0], step[1])
        cap = obj.apply_move(cx, cy, step[0], step[1])
        no_capture_count = 0 if cap else no_capture_count + 1
        cx, cy = step[0], step[1]

    tour_num += 1

    if obj.is_draw(no_capture_count):
        game_over = True; winner = None; mode_ia_vs_ia = False; return
    if not obj.has_any_move(noir):
        game_over = True; winner = white; mode_ia_vs_ia = False; return
    if not obj.has_any_move(white):
        game_over = True; winner = noir; mode_ia_vs_ia = False; return

    ia_vs_ia_current_color = white if ia_vs_ia_current_color == noir else noir


if __name__ == "__main__":
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()

                if button_reset.collidepoint(mx, my):
                    reset_game()
                    if joueur_color == white:
                        draw_board()
                        ia_joue()
                        tour = white

                elif button_play_noir.collidepoint(mx, my):
                    joueur_color = noir
                    reset_game()

                elif button_play_white.collidepoint(mx, my):
                    joueur_color = white
                    reset_game()
                    draw_board()
                    ia_joue()
                    tour = white

                elif button_ia_vs_ia.collidepoint(mx, my):
                    reset_game()
                    mode_ia_vs_ia = True
                    ia_vs_ia_current_color = noir


                else:
                    knob_x = slider_x + int((DEPTH - depth_min) / (depth_max - depth_min) * slider_w)
                    if abs(mx - knob_x) < 14 and abs(my - (slider_y + slider_h // 2)) < 14:
                        slider_dragging = True

                    elif not game_over:
                        row, col = pixel_to_board(mx, my)

                        if not obj.is_in_border(row, col):
                            pass

                        elif chain_piece:
                            fx, fy = chain_piece
                            caps, _ = obj.get_all_mvt(fx, fy)
                            clicked_path = None
                            for path in caps:
                                if path[0] == (row, col):
                                    clicked_path = path
                                    break
                            if clicked_path:
                                animate_move(fx, fy, row, col)
                                cap = obj.apply_move(fx, fy, row, col)
                                no_capture_count = 0 if cap else no_capture_count + 1
                                new_caps, _ = obj.get_all_mvt(row, col)
                                if new_caps:
                                    chain_piece = (row, col)
                                    selected = (row, col)
                                    valid_caps = new_caps
                                    valid_mvts = []
                                else:
                                    chain_piece = None
                                    selected = None
                                    valid_caps = []
                                    valid_mvts = []
                                    fin_tour_joueur()

                        else:
                            if obj.there_is_pion(row, col) and obj.board[row][col].color == joueur_color and tour == joueur_color:
                                selected = (row, col)
                                caps, mvts = obj.get_all_mvt(row, col)
                                if obj.must_capture(joueur_color):
                                    valid_caps = caps
                                    valid_mvts = []
                                else:
                                    valid_caps = caps
                                    valid_mvts = mvts

                            elif selected:
                                sx, sy = selected
                                clicked_path = None
                                for path in valid_caps:
                                    if path[0] == (row, col):
                                        clicked_path = path
                                        break

                                if clicked_path:
                                    animate_move(sx, sy, row, col)
                                    cap = obj.apply_move(sx, sy, row, col)
                                    no_capture_count = 0 if cap else no_capture_count + 1
                                    new_caps, _ = obj.get_all_mvt(row, col)
                                    if new_caps:
                                        chain_piece = (row, col)
                                        selected = (row, col)
                                        valid_caps = new_caps
                                        valid_mvts = []
                                    else:
                                        chain_piece = None
                                        selected = None
                                        valid_caps = []
                                        valid_mvts = []
                                        fin_tour_joueur()

                                elif (row, col) in valid_mvts:
                                    animate_move(sx, sy, row, col)
                                    cap = obj.apply_move(sx, sy, row, col)
                                    no_capture_count = 0 if cap else no_capture_count + 1
                                    selected = None
                                    valid_caps = []
                                    valid_mvts = []
                                    fin_tour_joueur()

                                else:
                                    selected = None
                                    valid_caps = []
                                    valid_mvts = []

            if event.type == pygame.MOUSEBUTTONUP:
                slider_dragging = False

            if event.type == pygame.MOUSEMOTION and slider_dragging:
                mx, _ = pygame.mouse.get_pos()
                ratio = (mx - slider_x) / slider_w
                ratio = max(0.0, min(1.0, ratio))
                DEPTH = depth_min + round(ratio * (depth_max - depth_min))

        if mode_ia_vs_ia and not game_over:
            ia_vs_ia_step()
        draw_board()
        clock.tick(60)

    pygame.quit()