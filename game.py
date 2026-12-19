import random
import math
import os
import struct
import sys

import moderngl
import pygame

import vmath
import sounds
from mesh import make_mesh
from shade import make_shade
from water import make_water
from particles import Particles
from smoke import Smoke

def step(x, a, b):
    return (min(max(x, a), b) - a) / (b - a)

def smoothstep(x, a, b):
    x = step(x, a, b)
    return x * x * (3 - 2 * x)

def smootherstep(x, a, b):
    x = step(x, a, b)
    return x * x * x * (x * (x * 6 - 15) + 10)

assets = os.path.join(os.path.dirname(__file__), 'assets')
shaders = os.path.join(os.path.dirname(__file__), 'shaders')

ctx = moderngl.get_context()

size = pygame.display.get_window_size()
ctx.screen.size = size

for name in os.listdir(shaders):
    with open(os.path.join(shaders, name)) as f:
        ctx.shaders[name] = f.read()

image = ctx.texture(size, 'rgba8unorm')
depth = ctx.texture(size, 'depth24plus')
framebuffer = ctx.framebuffer([image, depth])
color_framebuffer = ctx.framebuffer([image])

uniform_buffer = ctx.buffer(size=96)

water = make_water(uniform_buffer, depth, color_framebuffer)
sand = make_mesh(uniform_buffer, os.path.join(assets, 'sand.bin'), framebuffer)
start = make_mesh(uniform_buffer, os.path.join(assets, 'start.bin'), framebuffer, blending=True)
sign = make_mesh(uniform_buffer, os.path.join(assets, 'sign.bin'), framebuffer)
fish = make_mesh(uniform_buffer, os.path.join(assets, 'fish.bin'), framebuffer)
shotgun = make_mesh(uniform_buffer, os.path.join(assets, 'shotgun.bin'), framebuffer)

shade = make_shade(color_framebuffer)

particles = Particles(uniform_buffer, os.path.join(assets, 'particle.bin'), framebuffer)
smoke = Smoke(uniform_buffer, os.path.join(assets, 'particle.bin'), framebuffer)

eye = (6.4, 0.0, 3.5)
light = (3.0, 4.0, 30.0)

def load_texture(name):
    img = pygame.image.load(name)
    pixels = pygame.image.tobytes(img, 'RGBA', True)
    return ctx.texture(img.get_size(), 'rgba8unorm', pixels)

def update_camera(target, fov):
    aspect = size[0] / size[1]
    camera = moderngl.camera(eye, target, aspect=aspect, fov=fov)
    uniform_buffer.write(struct.pack('64s3f4x3f4x', camera, *eye, *light))

def render_model(model, position, rotation):
    model['Position'] = position
    model['Rotation'] = rotation
    model.run()

def render_water():
    water['Time'] = g.now
    water['WaterLevel'] = 1.0 + math.sin(g.now) * 0.5
    water.run()


def make_screen(lines):
    font = pygame.font.Font(None, 64)
    surface = pygame.Surface(size)
    for i, line in enumerate(lines):
        text = font.render(line, True, 'white')
        surface.blit(text, ((size[0] - text.get_width()) // 2, size[1] // 2 - 40 * len(lines) + i * 80))
    return ctx.texture(size, 'rgba8unorm', pygame.image.tobytes(surface, 'RGBA', True))


start_screen = make_screen(['Click to Start'])
paused_screen = make_screen(['Paused', 'press [ENTER] to continue', 'press [ESCAPE] to exit'])
game_over = load_texture(os.path.join(assets, 'game-over.png'))
you_win = load_texture(os.path.join(assets, 'you-win.png'))


class WaveSound:
    def __init__(self):
        self.wave_played = False

    def update(self):
        if math.sin(g.now) > -0.4 and not self.wave_played:
            sounds.wave.play()
            self.wave_played = True

        if math.sin(g.now) < -0.8:
            self.wave_played = False


wave = WaveSound()


class Fishes:
    def __init__(self):
        self.fishes = [
            (vmath.rand(-0.5, 0.5), vmath.rand(-0.5, 0.5), vmath.rand(-0.5, 0.5), vmath.rand(-0.5, 0.5))
            for _ in range(10)
        ]
        self.visible_fishes = [False] * 10
        self.rotations = [vmath.random_quaternion() for _ in range(10)]
        self.delta_rotations = [
            vmath.axis_angle(vmath.qtransform(vmath.random_quaternion(), (1.0, 0.0, 0.0)), 0.05)
            for _ in range(10)
        ]

    def render(self):
        self.rotations = [vmath.quatmul(self.delta_rotations[i], self.rotations[i]) for i in range(10)]
        for i in range(10):
            x, y, z, w = self.fishes[i]
            z += math.sin(g.now * 1.0 + w * 6.0) * 6.0
            if not self.visible_fishes[i]:
                if math.sin(g.now * 1.0 + w * 6.0) < -0.8:
                    self.visible_fishes[i] = True
            x, y, z = x * 10.0 - 16.0, y + (i - 4.5) * 3.0, z
            if self.visible_fishes[i]:
                render_model(fish, (x, y, z), self.rotations[i])

    def render_ending(self):
        self.rotations = [vmath.quatmul(self.delta_rotations[i], self.rotations[i]) for i in range(10)]
        for i in range(10):
            x, y, z, w = self.fishes[i]
            z += math.sin(g.now * 1.0 + w * 6.0) * 6.0
            if self.visible_fishes[i]:
                if math.sin(g.now * 1.0 + w * 6.0) < -0.8:
                    self.visible_fishes[i] = False
            x, y, z = x * 10.0 - 16.0, y + (i - 4.5) * 3.0, z
            if self.visible_fishes[i]:
                render_model(fish, (x, y, z), self.rotations[i])


class SceneFadeOutLoose:
    def __init__(self, fishes):
        self.fishes = fishes
        self.start = g.now

    def render(self):
        elapsed = g.now - self.start

        shade_alpha = smoothstep(elapsed, 0.0, 3.0)

        camera_target = (5.68, 0.0, 2.9 + 0.55)
        update_camera(camera_target, fov=50.0)

        sand.run()
        self.fishes.render_ending()
        render_water()

        shade['Color'] = (0.0, 0.0, 0.0, shade_alpha)
        shade.run()

        if elapsed > 3.0:
            w, h = image.size
            ctx.copy_texture(game_over, image, dst_offset=((w - 600) // 2, (h - 400) // 2))

        if elapsed > 4.0:
            if g.confirm:
                g.frame = 0
                g.voices = []
                g.voice_free = 0.0
                g.now = 0.0
                g.scene = SceneFadeIn()


class SceneFadeOutWin:
    def __init__(self, fishes):
        self.fishes = fishes
        self.start = g.now

    def render(self):
        elapsed = g.now - self.start

        shade_alpha = smoothstep(elapsed, 0.0, 1.0)

        camera_target = (5.68, 0.0, 2.9 + 0.55)
        update_camera(camera_target, fov=50.0)

        sand.run()
        self.fishes.render_ending()
        render_water()

        shade['Color'] = (0.0, 0.0, 0.0, shade_alpha)
        shade.run()

        if elapsed > 3.0:
            w, h = image.size
            ctx.copy_texture(you_win, image, dst_offset=((w - 600) // 2, (h - 400) // 2))

        if elapsed > 4.0:
            if g.confirm:
                g.frame = 0
                g.voices = []
                g.voice_free = 0.0
                g.now = 0.0
                g.scene = SceneFadeIn()


class ScenePlay:
    def __init__(self):
        pygame.mixer.music.play()
        self.fishes = Fishes()
        self.start = g.now
        self.shot = False
        self.hits = 0
        self.out_at = None
        self.ending = False

    def render(self):
        elapsed = g.now - self.start
        mouse = pygame.mouse.get_pos()
        mx = mouse[0] / size[0] * 2.0 - 1.0
        my = 1.0 - mouse[1] / size[1] * 2.0
        camera_target = (5.68, 0.0, 2.9 + 0.55)
        gun_position = (5.96, 0.38, 3.25)
        gun_rotation = vmath.quatmul(vmath.rz(-mx * 0.65), vmath.ry(my * 0.5))
        update_camera(camera_target, fov=50.0)
        sand.run()
        render_model(shotgun, gun_position, gun_rotation)
        if self.ending:
            self.fishes.render_ending()
        else:
            self.fishes.render()
        particles.update()
        smoke.update()
        particles.render()
        smoke.render()
        render_water()

        if elapsed > 60.0 or (self.ending and not any(self.fishes.visible_fishes) and g.now >= g.voice_free):
            if self.hits >= 100:
                g.scene = SceneFadeOutWin(self.fishes)
            else:
                g.voices = []
                g.scene = SceneFadeOutLoose(self.fishes)

        if 'mouse1' in g.keys and not self.shot:
            self.shot = True
            sounds.shooting.play()
            aspect = size[0] / size[1]
            a, b = vmath.unproject(eye, camera_target, aspect=aspect, fov=50.0, x=mx, y=my)
            x, y, z = gun_position
            smoke_position = list(vmath.add(gun_position, vmath.qtransform(gun_rotation, (-0.5, 0.0, 0.05))))
            smoke_direction = vmath.qtransform(gun_rotation, (-0.2, 0.0, 0.0))

            for _ in range(30):
                velocity = list(vmath.qtransform(vmath.random_quaternion(), (vmath.rand(0.02, 0.023), 0.0, 0.0)))
                velocity = vmath.add(velocity, smoke_direction)
                smoke.add(smoke_position, velocity, vmath.random_quaternion(), vmath.rand(0.1, 0.2), (0.5, 0.5, 0.5), random.randint(10, 14))

            hit = False
            for i in range(10):
                if not self.fishes.visible_fishes[i]:
                    continue
                x, y, z, w = self.fishes.fishes[i]
                z += math.sin(g.now * 1.0 + w * 6.0) * 6.0
                x, y, z = x * 10.0 - 16.0, y + (i - 4.5) * 3.0, z
                if vmath.point_line_distance((x, y, z), a, b) < 2.0:
                    hit = True
                    for _ in range(100):
                        rotation = vmath.random_quaternion()
                        scale = vmath.rand(0.5, 1.0)
                        velocity = list(vmath.qtransform(vmath.random_quaternion(), (vmath.rand(0.03, 0.12), 0.0, 0.0)))
                        velocity[2] += 0.1
                        particles.add([x, y, z], velocity, rotation, scale, (0.8, 0.0, 0.0))
                    x, y, z = vmath.rand(-0.5, 0.5), vmath.rand(-0.5, 0.5), vmath.rand(-0.5, 0.5)
                    w = vmath.rand(-0.1, 0.1) - (g.now * 1.0 + math.pi / 2.0) / 6.0
                    self.fishes.fishes[i] = x, y, z, w
                    self.fishes.rotations[i] = vmath.random_quaternion()

            if hit:
                self.hits += 1
                if self.hits == 1:
                    say(sounds.fishing, 1.66)

                if self.hits == 7:
                    say(sounds.red_sea, 2.68)

                if self.hits == 16:
                    say(sounds.reload, 3.14)

                if self.hits == 27:
                    say(sounds.hobby, 1.99)

                if self.hits == 34:
                    say(sounds.feeding_fish, 2.54)

                if self.hits == 43:
                    say(sounds.endangered, 2.55)

                if self.hits == 52:
                    say(sounds.not_fair, 4.76)

                if self.hits == 67:
                    say(sounds.fisherman, 5.56)

                if self.hits == 84:
                    say(sounds.new_specie, 4.67)

                if self.hits == 99:
                    self.out_at = say(sounds.i_am_out, 4.58)

                if self.out_at is not None and g.now > self.out_at + 1.1 and not self.ending:
                    self.ending = True
                    say(sounds.come_back, 2.17)

        if 'mouse1' not in g.keys:
            self.shot = False


class SceneIntro:
    def __init__(self):
        self.start = g.now
        self.voice_sign = sounds.sign
        self.voice_fish_music = sounds.fish_music

    def render(self):
        elapsed = g.now - self.start
        wave.update()

        if elapsed > 9.0 and self.voice_sign:
            say(self.voice_sign, 4.14)
            self.voice_sign = None

        if elapsed > 13.0 and self.voice_fish_music:
            say(self.voice_fish_music, 3.47)
            self.voice_fish_music = None

        z = smootherstep(elapsed, 1.0, 5.0) * 0.55
        y = smootherstep(elapsed, 6.0, 9.0) * 0.225
        y -= smootherstep(elapsed, 12.0, 15.0) * 0.225
        fov = 45.0 + smootherstep(elapsed, 12.0, 15.0) * 5.0
        start_alpha = 0.8 - smoothstep(elapsed, 0.0, 0.3) * 0.8

        update_camera((5.68, -y, 2.9 + z), fov=fov)
        sand.run()

        start['Alpha'] = start_alpha
        start.run()

        sign.run()

        render_water()

        if elapsed > 15.0:
            g.scene = ScenePlay()


class SceneFadeIn:
    def __init__(self):
        self.start = g.now

    def render(self):
        elapsed = g.now - self.start
        wave.update()

        shade_alpha = 1.0 - smoothstep(elapsed, 0.0, 1.0)
        start_alpha = smoothstep(elapsed, 7.1, 7.6)

        mouse = pygame.mouse.get_pos()
        mx = mouse[0] / size[0] * 2.0 - 1.0
        my = 1.0 - mouse[1] / size[1] * 2.0

        hovering_start = elapsed > 7.5 and -0.23 < mx < 0.23 and 0.035 < my < 0.3

        if hovering_start:
            start_alpha = 0.8

        update_camera((5.68, 0.0, 2.9), fov=45.0)
        sand.run()

        start['Alpha'] = start_alpha
        start.run()

        render_water()

        shade['Color'] = (0.0, 0.0, 0.0, shade_alpha)
        shade.run()

        if hovering_start and 'mouse1' in g.keys:
            pygame.mixer.music.stop()
            g.scene = SceneIntro()


class SceneStart:
    def render(self):
        ctx.copy_texture(start_screen, image)

        if g.confirm:
            g.frame = 0
            g.voices = []
            g.voice_free = 0.0
            g.now = 0.0
            g.scene = SceneFadeIn()


class g:
    scene = SceneStart()
    frame = 0
    now = 0.0
    keys = set()
    confirm = False
    paused = False
    music = False
    voices = []
    voice_free = 0.0


def say(sound, length):
    at = max(g.now, g.voice_free)
    g.voice_free = at + length + 0.6
    g.voices.append((at, sound))
    return at


def pause():
    g.paused = True
    g.keys.clear()
    g.music = pygame.mixer.music.get_busy()
    pygame.mixer.pause()
    if g.music:
        pygame.mixer.music.pause()


def unpause():
    g.paused = False
    g.keys.clear()
    pygame.mixer.unpause()
    if g.music:
        pygame.mixer.music.unpause()


def frame():
    g.confirm = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        enter = event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
        click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1

        if escape and sys.platform != 'emscripten' and (g.paused or isinstance(g.scene, SceneStart)):
            pygame.quit()
            raise SystemExit

        if g.paused:
            if escape:
                unpause()
                pygame.mixer.stop()
                pygame.mixer.music.stop()
                g.voices = []
                g.voice_free = 0.0
                g.scene = SceneStart()
            if enter or click:
                unpause()
            continue

        if escape and not isinstance(g.scene, SceneStart):
            pause()
            continue

        if enter or click:
            g.confirm = True

        if event.type == pygame.MOUSEBUTTONDOWN:
            g.keys.add(f'mouse{event.button}')

        if event.type == pygame.MOUSEBUTTONUP:
            g.keys.discard(f'mouse{event.button}')

        if event.type == pygame.KEYDOWN:
            g.keys.add(event.key)

        if event.type == pygame.KEYUP:
            g.keys.discard(event.key)

    if g.paused:
        ctx.start_frame()
        ctx.copy_texture(paused_screen, ctx.screen)
        ctx.end_frame()
        pygame.display.flip()
        return

    g.now = g.frame / 60.0
    g.frame += 1

    while g.voices and g.voices[0][0] <= g.now:
        g.voices.pop(0)[1].play()

    ctx.start_frame()
    framebuffer.clear()

    g.scene.render()

    ctx.present(image)
    pygame.display.flip()
