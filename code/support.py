import pygame
from csv import reader
from functools import lru_cache
from os import walk

def clock_time(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f'{minutes}:{seconds:02}'

def import_csv_layout(path):
    terrain_map = []

    with open(path) as level_map:
        layout = reader(level_map, delimiter = ',')
        for row in layout:
            terrain_map.append(list(row))

    return terrain_map

@lru_cache(maxsize = None)
def load_image(path):
    """Each file is read once and shared, so copy an image before drawing on it."""
    return pygame.image.load(path).convert_alpha()

@lru_cache(maxsize = None)
def import_folder(path):
    surface_list = []

    for folder_name, sub_folders, img_files in walk(path):
        # the map picks images by position, so the order must not depend on the OS
        for img in sorted(img_files):
            full_path = path + '/' + img
            surface_list.append(load_image(full_path))

    return tuple(surface_list)

def tinted(picture, added, taken = (0, 0, 0)):
    """A copy in other colours."""
    picture = picture.copy() # the original is shared
    picture.fill(taken, special_flags = pygame.BLEND_RGB_SUB)
    picture.fill(added, special_flags = pygame.BLEND_RGB_ADD)
    return picture
