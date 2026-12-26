import sys
import pygame as pg
from physics import Ball, V, W, H, DT, energy, step

INK, DIM, MINT = "#edf5ff", "#9fb1c9", "#60e8cc"
COLORS = [MINT, "#ffaf72", "#93a5ff", "#f789b1", "#66caff", "#f7dc79"]
FIELD = pg.Rect(24, 92, W, H)
ORIGIN = V(FIELD.topleft)
buttons = []


def scene(index):
    if index == 0:
        return [Ball((156, 260), (220, 0), 30, 2),
                Ball((560, 260), (0, 0), 30, 2, 1)]
    if index == 1:
        return [Ball((140, 260), (255, 0), 19, 1),
                Ball((490, 260), (0, 0), 42, 5, 1)]
    return [Ball((128 + i % 3 * 265, 100 + i // 3 * 270),
                 v, 23 + i % 3 * 6, i % 3 + 1, i)
            for i, v in enumerate([(168, 94), (-75, 120), (-126, 16),
                                   (83, -120), (117, -65), (-152, -84)])]


def text(s, x, y, size=17, color=INK, bold=False, center=False):
    key = size, bold
    if key not in fonts:
        fonts[key] = pg.font.SysFont("segoeui,dejavusans,arial", size, bold)
    img = fonts[key].render(str(s), True, color)
    screen.blit(img, img.get_rect(center=(x,y)) if center else (x,y))


def button(rect, label, action, active=False):
    box = pg.Rect(rect)
    buttons.append((box, action))
    bg = MINT if active else "#384d68" if box.collidepoint(mouse) else "#223249"
    pg.draw.rect(screen, bg, box, border_radius=8)
    text(label, *box.center, 16, "#09242c" if active else INK, True, True)


def arrow(p, v, color):
    if v.length() < 5:
        return
    tip = p + v
    u = v.normalize() * min(9, v.length()/2)
    pg.draw.line(screen, color, p, tip, 2)
    pg.draw.polygon(screen, color, [tip, tip-u.rotate(28), tip-u.rotate(-28)])


def disk(p, r, m, c):
    pg.draw.circle(screen, "#080f1c", p+(0,4), r)
    pg.draw.circle(screen, c, p, r)
    pg.draw.circle(screen, "#e5faff", p, r, 1)
    text(m, *p, 16, "#102035", True, True)


def valid(p):
    return (len(balls) < 70 and radius <= p.x <= W-radius
            and radius <= p.y <= H-radius
            and all(p.distance_to(a.p) >= radius+a.r for a in balls))


def launch(point):
    v = (V(point)-ORIGIN-start)*2
    if v.length() > 600:
        v.scale_to_length(600)
    return v


def action(key):
    global balls, paused, vectors, mass, radius, rate, preset, start
    start = None
    if key == "pause":
        paused = not paused
    elif key == "step":
        paused = True
        for _ in range(4):
            step(balls)
    elif key == "clear":
        balls = []
    elif key == "vectors":
        vectors = not vectors
    elif key.startswith("scene"):
        preset = int(key[-1])
        balls = scene(preset)
        paused = True
    elif key.startswith("rate"):
        rate = int(key[-1])
    elif key in ("m+", "m-"):
        mass = max(1, min(10, mass + (1 if key=="m+" else -1)))
    elif key in ("r+", "r-"):
        radius = max(14, min(50, radius + (3 if key=="r+" else -3)))


def draw():
    buttons.clear()
    screen.fill("#0a1120")
    text("Упругие столкновения", 24, 19, 29, INK, True)
    text("Пауза" if paused or start is not None else "В движении", 26, 59, 16, MINT)
    for x, name, value in [(435,"ШАРОВ",len(balls)), (535,"ЭНЕРГИЯ",f"{energy(balls):.3f} Дж"),
                           (707,"СКОРОСТЬ",f"× {rates[rate]:g}")]:
        text(name,x,21,13,DIM,True)
        text(value,x,41,21,INK,True)
    screen.blit(grid, FIELD)
    screen.set_clip(FIELD)
    for a in balls:
        p = a.p + ORIGIN
        disk(p,a.r,a.m,COLORS[a.color])
        if vectors and a.v.length_squared():
            arrow(p + a.v.normalize()*a.r, a.v*0.28, COLORS[a.color])
    if start is not None:
        disk(start+ORIGIN,radius,mass,COLORS[len(balls)%6])
        arrow(start+ORIGIN, launch(mouse)/2, INK)
    elif FIELD.collidepoint(mouse):
        p = V(mouse)-ORIGIN
        pg.draw.circle(screen, MINT if valid(p) else "#ef7882",mouse,radius,2)
    screen.set_clip(None)
    pg.draw.rect(screen,"#415773",FIELD,2)
    button((24,630,138,42),"Пуск" if paused else "Пауза","pause",True)
    button((172,630,108,42),"Шаг","step")
    button((290,630,150,42),"Очистить","clear")
    button((450,630,142,42),"Векторы","vectors",vectors)
    for i,s in enumerate(rates):
        button((611+i*73,630,67,42),f"×{s:g}","rate"+str(i),rate==i)
    pg.draw.rect(screen,"#141f32",(848,20,288,652),border_radius=16)
    text("Опыты",868,36,23,INK,True)
    for i,name in enumerate(["Равные массы","Лёгкий и тяжёлый","Шесть шаров"]):
        button((868,81+i*48,248,39),name,"scene"+str(i))
    text("Новый шар",868,242,22,INK,True)
    for y,name,value,k in [(284,"Масса",f"{mass} кг","m"),(337,"Радиус",f"{radius} см","r")]:
        text(name,868,y+7,17,DIM)
        button((955,y,36,37),"−",k+"-")
        text(value,1036,y+18,16,INK,True,True)
        button((1080,y,36,37),"+",k+"+")
    text("Управление",868,406,21,INK,True)
    for i,line in enumerate(["ЛКМ  ·  добавить шар","Тяните в сторону запуска","ПКМ  ·  удалить шар","Пробел  ·  пуск / пауза","R  ·  повторить опыт","Число на шаре — масса в кг","Клетка — 40 см"]):
        text(line,868,453+28*i,16,DIM)
    pg.display.flip()


def handle(e):
    global start
    if e.type == pg.QUIT:
        return False
    if e.type == pg.KEYDOWN:
        if e.key == pg.K_ESCAPE:
            start = None
        elif e.key == pg.K_SPACE:
            action("pause")
        elif e.key == pg.K_r:
            action("scene"+str(preset))
    if e.type == pg.MOUSEBUTTONDOWN:
        p = V(e.pos)-ORIGIN
        if e.button == 1:
            for box,k in buttons:
                if box.collidepoint(e.pos):
                    action(k)
                    break
            else:
                if valid(p):
                    start = p
        elif e.button == 3:
            start = None
            for a in balls:
                if a.p.distance_to(p) <= a.r:
                    balls.remove(a)
                    break
    if e.type == pg.MOUSEBUTTONUP and e.button == 1 and start is not None:
        balls.append(Ball(start,launch(e.pos),radius,mass,len(balls)%6))
        start = None
    return True


if __name__ == "__main__":
    pg.display.init()
    pg.font.init()
    pg.display.set_caption("Физическая песочница")
    screen = pg.display.set_mode((1160,696), pg.SCALED | pg.RESIZABLE)
    fonts = {}
    grid = pg.Surface((W,H))
    grid.fill("#101c2e")
    for x in range(0,W,40):
        pg.draw.line(grid,"#1b2b42",(x,0),(x,H))
    for y in range(0,H,40):
        pg.draw.line(grid,"#1b2b42",(0,y),(W,y))
    rates = [0.25,1,2]
    rate, mass, radius, preset = 1, 2, 26, 2
    balls = scene(preset)
    paused, vectors, start = False, True, None
    clock = pg.time.Clock()
    acc = 0
    running = True
    while running:
        elapsed = min(clock.tick(60)/1000,0.05)
        for event in pg.event.get():
            running = handle(event) and running
        mouse = pg.mouse.get_pos()
        if not paused and start is None:
            acc += elapsed*rates[rate]
            while acc >= DT:
                step(balls)
                acc -= DT
        draw()
        if "--check" in sys.argv:
            pg.image.save(screen,"preview.png")
            break
    pg.quit()
