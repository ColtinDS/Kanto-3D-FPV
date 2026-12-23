"""Visual review from named locations, always on a disposable test fixture."""

from tests.scenery.sides import place

spots = [
    ("mail", 0, 4, 11, 2),
    ("posts", 0, 7, 14, 2),
    ("trees", 0, 11, 6, 2),
    ("mart", 1, 30, 8, 1),
    ("viridian", 1, 21, 10, 1),
    ("viridianN", 1, 32, 14, 2),
    ("pewter", 2, 17, 29, 3),
    ("cerulean", 3, 9, 16, 1),
    ("lavender", 4, 14, 15, 3),
    ("vermilion", 5, 24, 16, 3),
    ("celadon", 6, 7, 13, 1),
    ("fuchsia", 7, 26, 30, 3),
    ("cinnabar", 8, 9, 13, 2),
    ("saffron", 10, 20, 19, 2),
    ("one", 12, 15, 9, 1),
    ("isle", 16, 16, 8, 2),
    ("route1", 19, 13, 8, 2),
    ("route3", 21, 17, 7, 1),
    ("route12", 30, 10, 15, 2),
]
if __name__ == "__main__":
    for row in spots:
        try:
            place(*row)
        except AssertionError as error:
            print("check position", error)
