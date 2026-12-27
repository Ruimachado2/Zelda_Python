import pygame
from csv import reader
from os import walk

def import_csv_layout(path):
    terrain_map = []

    with open(path) as level_map:
        layout = reader(level_map, delimiter = ',')
        for row in layout:
            terrain_map.append(list(row))

    return terrain_map

def import_folder(path):
    surface_list = []

    for folder_name, sub_folders, img_files in walk(path):
        # the map picks images by position, so the order must not depend on the OS
        for img in sorted(img_files):
            full_path = path + '/' + img
            image_surface = pygame.image.load(full_path).convert_alpha()
            surface_list.append(image_surface)

    return surface_list