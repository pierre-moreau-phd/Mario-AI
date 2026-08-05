"""Vérif visuelle de l'extraction RAM : superpose tuiles solides (rouge),
Mario (bleu), ennemis (jaune) sur la frame réelle. Si ça colle -> extraction OK.
"""
import sys, numpy as np, pygame
from emu.marioenv import make_env, _reset, _step
from emu import obs as O

env = make_env()
o = _reset(env); info = {}
target = int(sys.argv[2]) if len(sys.argv) > 2 else 320
for _ in range(400):
    o, _, d, info = _step(env, 3)          # courir à droite
    if info.get("x_pos", 0) > target or d:
        break
ram = env.unwrapped.ram
frame = np.asarray(o, np.uint8)
sl = O.screen_left(ram); mc, mr = O.mario_rc(ram)
print(f"x_pos={info.get('x_pos')} screen_left={sl} mario_col/row=({mc},{mr}) "
      f"enemies={O.enemies_level(ram)}", flush=True)

pygame.init(); S = 3
surf = pygame.transform.scale(
    pygame.image.frombuffer(frame.tobytes(), (256, 240), "RGB"), (256 * S, 240 * S))


def box(col, row, color, a=90, outline=0):
    px, py = (col * 16 - sl) * S, (row * 16 + 32) * S
    if outline:
        pygame.draw.rect(surf, color, (px, py, 16 * S, 16 * S), outline)
    else:
        s = pygame.Surface((16 * S, 16 * S), pygame.SRCALPHA); s.fill((*color, a))
        surf.blit(s, (px, py))


for c in range(sl // 16 - 1, sl // 16 + 18):
    for r in range(13):
        if O.tile_at(c, r, ram) != 0:
            box(c, r, (255, 0, 255), outline=4)      # solide = contour magenta
box(mc, mr, (0, 200, 255), 170)                       # Mario = cyan
for ex, ey in O.enemies_level(ram):
    box(ex // 16, (ey - 32) // 16, (255, 240, 0), 200)  # ennemi = jaune
pygame.image.save(surf, sys.argv[1])
print("saved", sys.argv[1], flush=True)
