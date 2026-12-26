"""Jhon's sketchbook, a Christmas present from Christoph. He has it from the moment he first steps out of the lift. It holds the case and nothing
else, and apart from the dedication everything in it is by Jhon.

The ids of the journal are tests, see `Notebook` in web/js/sim/types.js: "<flag>", "read:<paper>" or "visited:<room>". The slips enter
themselves with the `means` of their fact. No line says where a slip lies or how the safe opens. Import world, never this module.
"""

# In Christoph's hand, and English in every language. The page adds "C."
DEDICATION = "To the world you may be one person; but to one person you may be the world."

JOURNAL = {
    "visited:corridor": "I was going to draw mountains in here. The mountains will have to wait.",
    "call_4": "Christoph rang. The pipes ask him the same thing all night: who? In 1962 somebody opened the old spring on purpose, and "
              "nobody ever said who.",
    "read:invitation": "New Year's Eve 1962, a masked ball. No mask, no ballroom. The doorman is made of clockwork and can't be "
                       "talked round.",
    "read:house_book": "Six people, six things, six rooms. One of each. I've had shorter shopping lists.",
    "read:spring_plan": "The spring comes up under six rooms. Somebody opened one of them. Herr Glocke went down and shut it. So it wasn't him.",
    "mask_taken": "I have a mask now. I'm a hare. Nobody is to draw this.",
    "visited:ballroom": "The Midnight Clock has three rings: who, with what, where. I turn them and say it aloud. In front of all of them.",
    "wrong_1": "Wrong. The clock is loud, but it doesn't bite. What is lit was right, and it stays lit.",
    "case_solved": "I said it, and forty-one people lay down. One didn't.",
}

NOTEBOOK = {"dedication": DEDICATION, "journal": [{"id": id, "text": text} for id, text in JOURNAL.items()]}
