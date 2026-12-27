'''
Lines, by trigger. Each trigger has its own lines and they are said only
once per playthrough.

Each line is (speaker, text, seconds on screen). The text is in English;
a translation would add another table with the same ids.
'''

LINES = {
    # The first time the player shoots at the Observer. The bullet goes
    # through it, and Merry speaks.
    "observer_shot": [
        ("Merry", "...", 1.5),
        ("Merry", "What are you?", 3.0),

        # Its only answer. For now it is always "???" in the box, so the
        # player knows something answered, not what.
        ("???", "...", 2.5),
    ],
}
