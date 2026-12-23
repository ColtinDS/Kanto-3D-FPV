"""Camera photos, reverse sides, and checks in other towns."""

from tests.scenery.sides import place

views = [
    ("pce", 1, 32, 21, 3),
    ("shop", 1, 35, 23, 2),
    ("lake", 1, 20, 21, 3),
    ("gate", 1, 21, 20, 2),
    ("pcfront", 1, 26, 32, 2),
    ("pcw", 1, 20, 24, 1),
    ("pcb", 1, 26, 18, 0),
    ("side", 1, 31, 24, 3),
    ("mtop", 1, 35, 25, 2),
    ("vir", 1, 25, 23, 2),
    ("house", 0, 7, 13, 2),
    ("pallet", 0, 12, 9, 2),
    ("pew", 2, 17, 31, 2),
    ("cer", 3, 26, 16, 3),
    ("lav", 4, 6, 10, 2),
    ("verm", 5, 15, 11, 2),
    ("isle", 16, 18, 10, 2),
    ("cinn", 8, 15, 17, 2),
    ("hall", 1, 36, 14, 2),
    ("cliff", 1, 12, 18, 2),
    ("trees", 1, 39, 21, 1),
    ("beach", 8, 6, 15, 0),
    ("original", 0, 7, 14, 2),
    ("sign", 0, 9, 15, 2),
    ("entry", 0, 12, 5, 2),
    ("seven", 17, 8, 11, 2),
    ("six", 18, 11, 17, 2),
    ("two", 13, 21, 13, 2),
    ("one", 12, 14, 12, 2),
    ("three", 14, 14, 33, 2),
    ("four", 15, 19, 26, 2),
    ("fivem", 16, 21, 10, 2),
]
if __name__ == "__main__":
    for case in views:
        place("ex" + case[0], *case[1:])
