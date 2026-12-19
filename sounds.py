import os

import pygame

assets = os.path.join(os.path.dirname(__file__), 'assets')

pygame.mixer.init()
pygame.mixer.music.load(os.path.join(assets, 'metal.ogg'))

shooting = pygame.mixer.Sound(os.path.join(assets, 'shotgun.ogg'))
wave = pygame.mixer.Sound(os.path.join(assets, 'wave.ogg'))

come_back = pygame.mixer.Sound(os.path.join(assets, 'come-back.ogg'))
endangered = pygame.mixer.Sound(os.path.join(assets, 'endangered.ogg'))
feeding_fish = pygame.mixer.Sound(os.path.join(assets, 'feeding-fish.ogg'))
fish_music = pygame.mixer.Sound(os.path.join(assets, 'fish-music.ogg'))
fisherman = pygame.mixer.Sound(os.path.join(assets, 'fisherman.ogg'))
fishing = pygame.mixer.Sound(os.path.join(assets, 'fishing.ogg'))
hobby = pygame.mixer.Sound(os.path.join(assets, 'hobby.ogg'))
i_am_out = pygame.mixer.Sound(os.path.join(assets, 'i-am-out.ogg'))
new_specie = pygame.mixer.Sound(os.path.join(assets, 'new-specie.ogg'))
no_water = pygame.mixer.Sound(os.path.join(assets, 'no-water.ogg'))
not_fair = pygame.mixer.Sound(os.path.join(assets, 'not-fair.ogg'))
red_sea = pygame.mixer.Sound(os.path.join(assets, 'red-sea.ogg'))
reload = pygame.mixer.Sound(os.path.join(assets, 'reload.ogg'))
sign = pygame.mixer.Sound(os.path.join(assets, 'sign.ogg'))

pygame.mixer.music.set_volume(0.34)
shooting.set_volume(0.16)
wave.set_volume(0.89)

come_back.set_volume(1.0)
endangered.set_volume(1.0)
feeding_fish.set_volume(1.0)
fish_music.set_volume(1.0)
fisherman.set_volume(1.0)
fishing.set_volume(1.0)
hobby.set_volume(1.0)
i_am_out.set_volume(1.0)
new_specie.set_volume(1.0)
no_water.set_volume(1.0)
not_fair.set_volume(1.0)
red_sea.set_volume(1.0)
reload.set_volume(1.0)
sign.set_volume(1.0)
