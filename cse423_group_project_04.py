from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random


# ==========================================
#  State & Config

WINDOW_WIDTH, WINDOW_HEIGHT = 1440, 900

# Game States
GAME_STATE = "MENU" 
DIFFICULTY_MULT = 1.0 

# Player (Mouse)
mouse_pos = {'x': 0, 'z': 0}
mouse_angle = 0
mouse_radius = 5
lives = 5

# --- PHYSICS ---
current_velocity = 0.0
MAX_SPEED = 8.0
ACCELERATION = 4.0
FRICTION = 0.6
ROTATION_SPEED = 20

# Game Logic
cheat_mode = False
stamina = 100
score = 0
current_level = 1
rand_var = 0

# ENEMY ANIMATION 
enemy_scale = 1.0
enemy_grow = True

# Enemies List
enemies = []

# Game Objects
cheese_pos = {'x': 50, 'z': -50}
cheese_radius = 5
walls = []

# 1. Speed Boost (Blue Sphere)
speed_pos = {'x': -200, 'z': 200}
speed_active = False
speed_timer = 0

# 2. Shield (Cyan Cube)
shield_pos = {'x': 200, 'z': -200}
shield_active = False
shield_timer = 0

# Map
GRID_SIZE = 400
SAFE_ZONE_EDGE = 40 

# Teleporters 
TP_OFFSET = 350
teleporters = [
    {'pos': {'x': -TP_OFFSET, 'z': -TP_OFFSET}, 'dest': {'x': TP_OFFSET, 'z': TP_OFFSET}},
    {'pos': {'x': TP_OFFSET, 'z': -TP_OFFSET}, 'dest': {'x': -TP_OFFSET, 'z': TP_OFFSET}},
    {'pos': {'x': -TP_OFFSET, 'z': TP_OFFSET}, 'dest': {'x': TP_OFFSET, 'z': -TP_OFFSET}},
    {'pos': {'x': TP_OFFSET, 'z': TP_OFFSET}, 'dest': {'x': -TP_OFFSET, 'z': -TP_OFFSET}},
]

# Camera
camera_mode = "CHASE"

# Initialization
# ==========================================
def spawn_enemy(e_type, x, z, base_speed, color):
    final_speed = base_speed * DIFFICULTY_MULT
    enemies.append({
        'type': e_type,
        'x': x,
        'z': z,
        'speed': final_speed,
        'color': color
    })

def init_game():
    global walls, mouse_pos, stamina, speed_active, shield_active, current_velocity, cheat_mode, score, current_level, enemies, lives
    
    # Walls
    walls = []
    for _ in range(25): 
        wx = random.randint(-18, 18) * 20
        wz = random.randint(-18, 18) * 20
        if abs(wx) > 100 and abs(wz) > 100:
            walls.append((wx, wz))
            
    # Reset State
    mouse_pos = {'x': 0, 'z': 0}
    stamina = 100
    current_velocity = 0.0
    cheat_mode = False
    score = 0
    current_level = 1
    lives = 5
    
    # Reset Powerups
    speed_active = False
    shield_active = False
    spawn_speed_item()
    spawn_shield_item()
    
    # Level 1: One Cat
    enemies = []
    spawn_enemy('CAT', 200, 200, 0.2, (1.0, 0.2, 0.2))

def check_level_progress():
    global current_level
    
    # LEVEL 2: At 5 Cheese
    if score == 5 and current_level == 1:
        current_level = 2
        spawn_enemy('DOG', -200, -200, 0.15, (0.6, 0.4, 0.2))
        print("LEVEL 2: BULLDOG RELEASED!")

    # LEVEL 3: At 15 Cheese (Maximum Difficulty)
    elif score == 15 and current_level == 2:
        current_level = 3
        spawn_enemy('CAT', -200, 200, 0.25, (0.6, 0.0, 0.8))
        print("LEVEL 3: DOUBLE CATS!")

def spawn_cheese():
    global cheese_pos
    cx = random.randint(-18, 18) * 20
    cz = random.randint(-18, 18) * 20
    cheese_pos = {'x': cx, 'z': cz}

def spawn_speed_item():
    global speed_pos
    px = random.randint(-18, 18) * 20
    pz = random.randint(-18, 18) * 20
    speed_pos = {'x': px, 'z': pz}

def spawn_shield_item():
    global shield_pos
    px = random.randint(-18, 18) * 20
    pz = random.randint(-18, 18) * 20
    shield_pos = {'x': px, 'z': pz}


# UI Functions
# ==========================================
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

def draw_rect(x, y, width, height, color):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex3f(x, y, 0)
    glVertex3f(x + width, y, 0)
    glVertex3f(x + width, y + height, 0)
    glVertex3f(x, y + height, 0)
    glEnd()

def draw_menu():
    #  glClearColor to match intro constraints 
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    
    # 1. DRAW BACKGROUND BUTTONS FIRST
    base_y = WINDOW_HEIGHT//2 + 20
    draw_rect(WINDOW_WIDTH//2 - 110, base_y - 45, 220, 30, (0.2, 0.2, 0.2))
    draw_rect(WINDOW_WIDTH//2 - 110, base_y - 85, 220, 30, (0.2, 0.2, 0.2))
    draw_rect(WINDOW_WIDTH//2 - 110, base_y - 125, 220, 30, (0.2, 0.2, 0.2))

    # 2. CLEAR DEPTH BUFFER
    glClear(GL_DEPTH_BUFFER_BIT)
    
    # 3. DRAW TEXT
    glColor3f(1, 0.8, 0)
    draw_text(WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 + 100, "3D CAT & MOUSE CHASE")
    
    glColor3f(1, 1, 1)
    draw_text(WINDOW_WIDTH//2 - 100, base_y, "SELECT DIFFICULTY:")
    
    glColor3f(0.4, 1.0, 0.4)
    draw_text(WINDOW_WIDTH//2 - 100, base_y - 40, "1. EASY (Slow)")
    glColor3f(1.0, 1.0, 0.4)
    draw_text(WINDOW_WIDTH//2 - 100, base_y - 80, "2. MEDIUM (Normal)")
    glColor3f(1.0, 0.4, 0.4)
    draw_text(WINDOW_WIDTH//2 - 100, base_y - 120, "3. HARD (Fast)")
    
    glColor3f(0.7, 0.7, 0.7)
    draw_text(WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 - 160, "Press Number Key to Start")

    # --- CONTROLS DISPLAY ---
    glColor3f(1, 1, 1)
    draw_text(WINDOW_WIDTH//2 - 50, WINDOW_HEIGHT//2 - 220, "CONTROLS:")
    glColor3f(0.8, 0.8, 0.8)
    draw_text(WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 - 250, "W / S : Move Forward / Backward")
    draw_text(WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 - 275, "A / D : Turn Left / Right")
    draw_text(WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 - 300, "C : Toggle Camera View")
    draw_text(WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 - 325, "X : Toggle Cheat Mode")

    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)
    glutSwapBuffers()

def draw_hud():

    glClear(GL_DEPTH_BUFFER_BIT)
    
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    
    # --- RADAR BORDERS FIRST ---
    glColor3f(0, 0.5, 0)
    draw_rect(WINDOW_WIDTH-120, 120, 100, 2, (0, 0.5, 0))
    draw_rect(WINDOW_WIDTH-120, 20, 100, 2, (0, 0.5, 0))
    draw_rect(WINDOW_WIDTH-120, 20, 2, 100, (0, 0.5, 0))
    draw_rect(WINDOW_WIDTH-20, 20, 2, 102, (0, 0.5, 0))
    
    # --- CLEAR DEPTH AGAIN FOR DOTS/TEXT ---
    glClear(GL_DEPTH_BUFFER_BIT)

    # Stats
    glColor3f(1, 1, 1)
    draw_text(20, WINDOW_HEIGHT - 30, f"Cheese: {score}") 
    draw_text(20, WINDOW_HEIGHT - 55, f"Level: {current_level}")
    
    glColor3f(1, 0.3, 0.3)
    draw_text(20, WINDOW_HEIGHT - 80, f"Lives: {lives}")

    diff_name = "MED"
    if DIFFICULTY_MULT < 1.0: diff_name = "EASY"
    elif DIFFICULTY_MULT > 1.0: diff_name = "HARD"
    glColor3f(1,1,1)
    draw_text(20, WINDOW_HEIGHT - 105, f"Diff: {diff_name}")

    # Alerts
    alert_y = 120
    min_dist = 9999
    for e in enemies:
        d = math.sqrt((mouse_pos['x'] - e['x'])**2 + (mouse_pos['z'] - e['z'])**2)
        if d < min_dist: min_dist = d
    
    if min_dist < 150 and not shield_active: 
        if int(rand_var * 0.1) % 2 == 0:
            glColor3f(1, 0, 0)
            draw_text(20, alert_y, "[ ! ] ENEMY NEAR")
        alert_y += 30

    if speed_active:
        glColor3f(0, 0.5, 1); draw_text(20, alert_y, ">> SPEED BOOST <<"); alert_y += 30
    
    if shield_active:
        if int(rand_var * 0.2) % 2 == 0: glColor3f(0, 1, 1)
        else: glColor3f(1, 1, 1)
        draw_text(20, alert_y, "[ SHIELD ACTIVE ]"); alert_y += 30

    if cheat_mode:
        glColor3f(1, 0.5, 0); draw_text(20, alert_y, "[ CHEAT ACTIVE ]")

    # --- RADAR LOGIC ---
    map_scale = 100 / (GRID_SIZE * 2) 
    
    # 1. Helper to draw Arrows (Triangle)
    def draw_arrow(wx, wz, angle, r, g, b):
        sx = (WINDOW_WIDTH - 70) + (wx * map_scale)
        sy = 70 + (wz * map_scale)
        
        glPushMatrix()
        glTranslatef(sx, sy, 0)
        glRotatef(-angle, 0, 0, 1) 
        
        glScalef(0.8, 0.8, 1.0)
        glColor3f(r, g, b)
        
        glBegin(GL_QUADS)
        glVertex3f(0, 6, 0)   
        glVertex3f(-4, -4, 0) 
        glVertex3f(4, -4, 0)  
        glVertex3f(4, -4, 0)  
        glEnd()
        glPopMatrix()

    # 2. Helper for Dots (Cheese)
    def draw_dot(wx, wz, r, g, b):
        sx = (WINDOW_WIDTH - 70) + (wx * map_scale)
        sy = 70 + (wz * map_scale)
        glColor3f(r, g, b)
        draw_rect(sx-3, sy-3, 6, 6, (r, g, b))

    # Draw Items
    draw_dot(cheese_pos['x'], cheese_pos['z'], 1, 1, 0) 
    
    # Draw Player Arrow 
    draw_arrow(mouse_pos['x'], mouse_pos['z'], mouse_angle + 180, 0, 1, 0)
    
    # Draw Enemy Arrows
    for e in enemies:
        dx = mouse_pos['x'] - e['x']
        dz = mouse_pos['z'] - e['z']
        e_angle = math.degrees(math.atan2(dx, dz))
        draw_arrow(e['x'], e['z'], e_angle, 1, 0, 0)

    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)

def draw_end_game_panel(title, subtitle, bg_color):
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity()
    
    cx, cy = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2
    w, h = 400, 200
    
    # 1. Draw Background Box
    draw_rect(cx - w//2 + 10, cy - h//2 - 10, w, h, (0.1, 0.1, 0.1)) # Shadow
    draw_rect(cx - w//2, cy - h//2, w, h, bg_color) # Bg
    
    # 2. CLEAR DEPTH
    glClear(GL_DEPTH_BUFFER_BIT)
    
    # 3. Draw Text
    glColor3f(1, 1, 1)
    draw_text(cx - 60, cy + 30, title)
    glColor3f(0.9, 0.9, 0.9)
    draw_text(cx - 90, cy - 20, subtitle)
    
    glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix(); glMatrixMode(GL_MODELVIEW)

# ==========================================
# 3D MODELS
# ==========================================
def draw_sphere(radius):
    gluSphere(gluNewQuadric(), radius, 10, 10)

def draw_cone(base, height):
    gluCylinder(gluNewQuadric(), base, 0, height, 10, 10)

def draw_cylinder(radius, height):
    gluCylinder(gluNewQuadric(), radius, radius, height, 10, 10)

def draw_mouse():
    glPushMatrix()
    glTranslatef(mouse_pos['x'], 3, mouse_pos['z'])
    glRotatef(mouse_angle, 0, 1, 0)
    
    # Shield 
    if shield_active:
        glColor3f(0, 1, 1) 
        glPushMatrix()
        glRotatef(rand_var * 5, 0, 1, 0) 
        draw_sphere(9)
        glPopMatrix()

    col = (0.0, 0.5, 1.0) if speed_active else (0.7, 0.7, 0.7)
    glColor3f(*col)
    glPushMatrix(); glScalef(0.6, 0.6, 1.0); draw_sphere(6); glPopMatrix()
    glColor3f(1.0, 0.6, 0.8) 
    glPushMatrix(); glTranslatef(3, 4, -2); draw_sphere(2.5); glPopMatrix()
    glPushMatrix(); glTranslatef(-3, 4, -2); draw_sphere(2.5); glPopMatrix()
    glColor3f(0, 0, 0)
    glPushMatrix(); glTranslatef(0, 0, -5.5); draw_sphere(1); glPopMatrix()
    glColor3f(*col)
    glPushMatrix(); glTranslatef(0, 0, 5); glScalef(0.5, 0.5, 3.0); draw_cone(1, 3); glPopMatrix()
    glPopMatrix()

def draw_cat_model(x, z, color):
    glPushMatrix()
    glTranslatef(x, 4, z)
    dx = mouse_pos['x'] - x
    dz = mouse_pos['z'] - z
    angle = math.degrees(math.atan2(dx, dz))
    glRotatef(angle, 0, 1, 0)
    
    # --- ANIMATION SCALE ---
    glScalef(enemy_scale, enemy_scale, enemy_scale)

    # LEGS
    glColor3f(*color)
    for lx in [-3, 3]: # Left/Right
        for lz in [-4, 4]: # Front/Back
            glPushMatrix()
            # Position leg relative to body center
            glTranslatef(lx, -2, lz)
            glRotatef(90, 1, 0, 0) 
            draw_cylinder(1.2, 5)  
            glPopMatrix()

    glColor3f(*color)
    glPushMatrix(); glScalef(1.0, 0.8, 1.8); draw_sphere(7); glPopMatrix() # Body
    glPushMatrix(); glTranslatef(0, 5, 6); draw_sphere(4.5); glPopMatrix() # Head
    
    # Eyes
    glColor3f(0, 0, 0)
    glPushMatrix(); glTranslatef(1.5, 6, 9.5); draw_sphere(0.8); glPopMatrix()
    glPushMatrix(); glTranslatef(-1.5, 6, 9.5); draw_sphere(0.8); glPopMatrix()
    
    # Ears
    ear_color = (color[0]*0.8, color[1]*0.8, color[2]*0.8)
    glColor3f(*ear_color)
    glPushMatrix(); glTranslatef(2.5, 8.5, 5.5); glRotatef(-15, 0, 0, 1); glRotatef(-90, 1, 0, 0); draw_cone(1.5, 3); glPopMatrix()
    glPushMatrix(); glTranslatef(-2.5, 8.5, 5.5); glRotatef(15, 0, 0, 1); glRotatef(-90, 1, 0, 0); draw_cone(1.5, 3); glPopMatrix()
    
    # Tail
    glColor3f(*color)
    glPushMatrix(); glTranslatef(0, 2, -6); glRotatef(45, 1, 0, 0); draw_cone(1.0, 8); glPopMatrix()
    glPopMatrix()

def draw_bulldog_model(x, z, color):
    glPushMatrix()
    glTranslatef(x, 6, z)
    dx = mouse_pos['x'] - x
    dz = mouse_pos['z'] - z
    angle = math.degrees(math.atan2(dx, dz))
    glRotatef(angle, 0, 1, 0)
    
    # --- ANIMATION SCALE ---
    glScalef(enemy_scale, enemy_scale, enemy_scale)
    
    # LEGS
    glColor3f(*color)
    for lx in [-5, 5]:
        for lz in [-6, 6]:
            glPushMatrix()
            glTranslatef(lx, -3, lz)
            glRotatef(90, 1, 0, 0)
            draw_cylinder(2.0, 5) 
            glPopMatrix()

    glColor3f(*color)
    glPushMatrix(); glScalef(1.2, 1.0, 1.5); glutSolidCube(12); glPopMatrix() # Body
    glPushMatrix(); glTranslatef(0, 4, 8); glutSolidCube(8); glPopMatrix() # Head
    
    glColor3f(0, 0, 0)
    glPushMatrix(); glTranslatef(2, 5, 12.1); draw_sphere(0.8); glPopMatrix() # Eye
    glPushMatrix(); glTranslatef(-2, 5, 12.1); draw_sphere(0.8); glPopMatrix() # Eye
    
    glColor3f(0.3, 0.3, 0.3)
    glPushMatrix(); glTranslatef(0, 4, 4); glScalef(1.1, 1.1, 0.2); glutSolidCube(9); glPopMatrix() # Collar
    glPopMatrix()

def draw_static_objects():
    # Cheese (Yellow Cone)
    glPushMatrix()
    glTranslatef(cheese_pos['x'], 5, cheese_pos['z'])
    glColor3f(1, 1, 0); glRotatef(rand_var * 2, 0, 1, 0)
    glPushMatrix(); glRotatef(-90, 1, 0, 0); draw_cone(6, 10); glPopMatrix()
    glPopMatrix()
    
    # Speed Powerup (Blue Sphere)
    glPushMatrix()
    glTranslatef(speed_pos['x'], 5, speed_pos['z'])
    glColor3f(0, 0.5, 1); draw_sphere(5) 
    glPopMatrix()

    # Shield Powerup (Cyan Cube - Rotating)
    glPushMatrix()
    glTranslatef(shield_pos['x'], 5, shield_pos['z'])
    glRotatef(rand_var * 3, 1, 1, 0)
    glColor3f(0, 1, 1); glutSolidCube(8) 
    glPopMatrix()

    # Walls
    glColor3f(0.3, 0.3, 0.8)
    for w in walls:
        glPushMatrix(); glTranslatef(w[0], 10, w[1]); glutSolidCube(20); glPopMatrix()
    
    # Teleporters
    for tp in teleporters:
        glPushMatrix()
        glTranslatef(tp['pos']['x'], 2, tp['pos']['z'])
        glRotatef(rand_var * 5, 0, 1, 0)
        glColor3f(1.0, 0.6, 0.1)
        for i in range(12):
            angle = math.radians(i * 30)
            px = math.cos(angle) * 15 
            pz = math.sin(angle) * 15
            glPushMatrix()
            glTranslatef(px, 0, pz)
            glTranslatef(0, math.sin(rand_var * 0.1 + i) * 2, 0)
            glRotatef(rand_var * 10, 1, 1, 1) 
            glutSolidCube(3)
            glPopMatrix()
        glPopMatrix()

def draw_arena():
    glBegin(GL_QUADS)
    for x in range(-GRID_SIZE, GRID_SIZE, 40):
        for z in range(-GRID_SIZE, GRID_SIZE, 40):
            if (x >= -40 and x < 40) and (z >= -40 and z < 40): glColor3f(0.0, 0.4, 0.0)
            elif (abs(x) + abs(z)) % 160 == 0: glColor3f(0.05, 0.05, 0.05)
            else:
                row = x // 40
                col = z // 40
                if (row + col) % 2 == 0: glColor3f(1.0, 1.0, 1.0) 
                else: glColor3f(0.6, 0.6, 0.6) 
            glVertex3f(x, 0, z); glVertex3f(x, 0, z+40)
            glVertex3f(x+40, 0, z+40); glVertex3f(x+40, 0, z)
    glEnd()

# ==========================================
# Logic 
# ==========================================
def check_collision(p1_x, p1_z, r1, p2_x, p2_z, r2):
    if abs(p1_x) < SAFE_ZONE_EDGE and abs(p1_z) < SAFE_ZONE_EDGE: return False 
    dist = math.sqrt((p1_x - p2_x)**2 + (p1_z - p2_z)**2)
    return dist < (r1 + r2)

def move_enemies():
    global GAME_STATE, lives, mouse_pos
    for e in enemies:
        dx = mouse_pos['x'] - e['x']
        dz = mouse_pos['z'] - e['z']
        dist = math.sqrt(dx**2 + dz**2)
        
        if dist > 1:
            vx = (dx / dist) * e['speed']
            vz = (dz / dist) * e['speed']
            SZ_LIMIT = SAFE_ZONE_EDGE + 10
            # X
            nx = e['x'] + vx
            col_x = False
            if abs(nx) < SZ_LIMIT and abs(e['z']) < SZ_LIMIT: col_x = True
            else:
                for w in walls:
                    if abs(nx - w[0]) < 18 and abs(e['z'] - w[1]) < 18: col_x = True; break
            if not col_x: e['x'] = nx
            # Z
            nz = e['z'] + vz
            col_z = False
            if abs(e['x']) < SZ_LIMIT and abs(nz) < SZ_LIMIT: col_z = True
            else:
                for w in walls:
                    if abs(e['x'] - w[0]) < 18 and abs(nz - w[1]) < 18: col_z = True; break
            if not col_z: e['z'] = nz
            
        # 2. SHIELD COLLISION LOGIC
        if shield_active:
            SHIELD_PUSH_RADIUS = 20 
            dx_new = mouse_pos['x'] - e['x']
            dz_new = mouse_pos['z'] - e['z']
            dist_new = math.sqrt(dx_new**2 + dz_new**2)
            
            if dist_new < SHIELD_PUSH_RADIUS:
                if dist_new == 0: dist_new = 0.01 
                push_x = -dx_new / dist_new 
                push_z = -dz_new / dist_new
                e['x'] = mouse_pos['x'] + (push_x * SHIELD_PUSH_RADIUS)
                e['z'] = mouse_pos['z'] + (push_z * SHIELD_PUSH_RADIUS)

        # 3. Game Over Collision Logic
        elif check_collision(mouse_pos['x'], mouse_pos['z'], 5, e['x'], e['z'], 8):
            lives -= 1
            if lives <= 0:
                GAME_STATE = "GAMEOVER"
            else:
                # Respawn at center 
                mouse_pos['x'] = 0
                mouse_pos['z'] = 0

def update_physics():
    global powerup_active, powerup_timer, cheat_mode, mouse_angle
    global speed_active, speed_timer, shield_active, shield_timer
    global score, GAME_STATE, rand_var, current_velocity, mouse_pos
    global enemy_scale, enemy_grow

    rand_var += 1
    if cheat_mode:
        dx = cheese_pos['x'] - mouse_pos['x']
        dz = cheese_pos['z'] - mouse_pos['z']
        mouse_angle = math.degrees(math.atan2(-dx, -dz))
        current_velocity = 5.0

    current_velocity *= FRICTION
    if abs(current_velocity) < 0.1: current_velocity = 0

    if current_velocity != 0:
        rad = math.radians(mouse_angle)
        dx = -math.sin(rad) * current_velocity
        dz = -math.cos(rad) * current_velocity
        nx = mouse_pos['x'] + dx
        col_x = False
        if not cheat_mode:
            for w in walls:
                if abs(nx - w[0]) < 15 and abs(mouse_pos['z'] - w[1]) < 15: col_x = True; break
        if not col_x and abs(nx) < (GRID_SIZE - 5): mouse_pos['x'] = nx
        nz = mouse_pos['z'] + dz
        col_z = False
        if not cheat_mode:
            for w in walls:
                if abs(mouse_pos['x'] - w[0]) < 15 and abs(nz - w[1]) < 15: col_z = True; break
        if not col_z and abs(nz) < (GRID_SIZE - 5): mouse_pos['z'] = nz
    
    # --- ENEMY ANIMATION LOGIC ---
    anim_spd = 0.02
    if enemy_grow:
        enemy_scale += anim_spd
        if enemy_scale >= 1.2: enemy_grow = False
    else:
        enemy_scale -= anim_spd
        if enemy_scale <= 0.8: enemy_grow = True

    # --- POWERUP TIMERS ---
    # Speed Boost
    if speed_active:
        speed_timer -= 1
        if speed_timer <= 0: speed_active = False
    
    # Shield
    if shield_active:
        shield_timer -= 1
        if shield_timer <= 0: shield_active = False

    # --- ITEM COLLISIONS ---
    # Cheese
    dist_cheese = math.sqrt((mouse_pos['x'] - cheese_pos['x'])**2 + (mouse_pos['z'] - cheese_pos['z'])**2)
    if dist_cheese < 10: score += 1; spawn_cheese(); check_level_progress()
            
    # Speed Boost Item
    dist_speed = math.sqrt((mouse_pos['x'] - speed_pos['x'])**2 + (mouse_pos['z'] - speed_pos['z'])**2)
    if dist_speed < 10:
        speed_active = True; speed_timer = 1000 
        spawn_speed_item()

    # Shield Item
    dist_shield = math.sqrt((mouse_pos['x'] - shield_pos['x'])**2 + (mouse_pos['z'] - shield_pos['z'])**2)
    if dist_shield < 10:
        shield_active = True; shield_timer = 1000
        spawn_shield_item()
        
    for tp in teleporters:
        dist_tp = math.sqrt((mouse_pos['x'] - tp['pos']['x'])**2 + (mouse_pos['z'] - tp['pos']['z'])**2)
        if dist_tp < 20: mouse_pos['x'] = tp['dest']['x']; mouse_pos['z'] = tp['dest']['z'] + 30; break 

def showScreen():
    if GAME_STATE == "MENU": draw_menu(); return
    
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    glMatrixMode(GL_PROJECTION); glLoadIdentity(); gluPerspective(45, 1.25, 0.1, 3000.0)
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()
    
    if camera_mode == "CHASE":
        rad = math.radians(mouse_angle)
        cam_x = mouse_pos['x'] + math.sin(rad) * 80
        cam_z = mouse_pos['z'] + math.cos(rad) * 80
        gluLookAt(cam_x, 80, cam_z, mouse_pos['x'], 10, mouse_pos['z'], 0, 1, 0)
    else: 
        # TACTICAL MODE
        gluLookAt(0, 950, 50, 0, 0, 0, 0, 1, 0)
    
    draw_arena()
    
    if GAME_STATE != "MENU":
        draw_mouse()
        draw_static_objects()
        for e in enemies:
            if e['type'] == 'CAT': draw_cat_model(e['x'], e['z'], e['color'])
            elif e['type'] == 'DOG': draw_bulldog_model(e['x'], e['z'], e['color'])
    
    draw_hud()
    
    if GAME_STATE == "GAMEOVER": 
        draw_end_game_panel("GAME OVER", "Caught by the Enemy! Press R", (0.5, 0, 0))
    elif GAME_STATE == "WIN": 
        draw_end_game_panel("VICTORY!", "You escaped! Press R", (0, 0.5, 0))

    glutSwapBuffers()

def idle():
    if GAME_STATE == "PLAYING":
        move_enemies()
        update_physics()
    glutPostRedisplay()

def keyboard(key, x, y):
    global GAME_STATE, win, score, camera_mode, mouse_angle, current_velocity, cheat_mode, DIFFICULTY_MULT
    
    if GAME_STATE == "MENU":
        if key == b'1': DIFFICULTY_MULT = 0.75; init_game(); GAME_STATE = "PLAYING"
        elif key == b'2': DIFFICULTY_MULT = 1.0; init_game(); GAME_STATE = "PLAYING"
        elif key == b'3': DIFFICULTY_MULT = 1.5; init_game(); GAME_STATE = "PLAYING"
        return

    if GAME_STATE == "GAMEOVER" or GAME_STATE == "WIN":
        if key == b'r': GAME_STATE = "MENU"
        return

    if key == b'c': camera_mode = "TACTICAL" if camera_mode == "CHASE" else "CHASE"
    if key == b'x': cheat_mode = not cheat_mode

    if not cheat_mode and GAME_STATE == "PLAYING":
        if key == b'a': mouse_angle += ROTATION_SPEED
        if key == b'd': mouse_angle -= ROTATION_SPEED
        cap = MAX_SPEED
        acc = ACCELERATION 
        
        # Apply Speed Boost Multiplier
        if speed_active: cap *= 2.0; acc *= 2.0
        
        gx = int(mouse_pos['x'] // 40) * 40
        gz = int(mouse_pos['z'] // 40) * 40
        if (abs(gx) + abs(gz)) % 160 == 0: cap *= 0.5 
        
        if key == b'w': 
            current_velocity += acc
            if current_velocity > cap: current_velocity = cap
        if key == b's': 
            current_velocity -= acc
            if current_velocity < -cap: current_velocity = -cap

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutCreateWindow(b"3D Cat & Mouse Chase Game")
    init_game(); spawn_cheese(); spawn_speed_item(); spawn_shield_item()
    
    glEnable(GL_DEPTH_TEST) 
    
    glutDisplayFunc(showScreen); glutIdleFunc(idle); glutKeyboardFunc(keyboard); glutMainLoop()

if __name__ == "__main__":
    main()