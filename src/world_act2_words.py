"""Everything that is said and written in "The Night of the Masks": items, papers, the safe, dialogues, endings.

Shapes as in world.py, whose helpers it uses. Import world, never this module.
"""
from world import C, E, J, W, aside, says, scene, thing
from world_act2_case import PLACE, TOOL, WHO

ITEMS = {
    "hare_mask": thing("key", "Hare mask", "Papier-mâché, with one bent ear. The doorman lets masks into the ballroom."),
    "tower_key": thing("key", "Tower key", "Large and worn thin. Opens the bell tower, behind the chapel."),
}

PUZZLES = {
    "safe": {
        "kind": "dials", "title": "The director's safe",
        "prompt": "Three number dials in an iron door. Under them somebody has scratched: \"The dance first. Then the doctor.\"",
        "labels": ["First", "Second", "Third"], "max": 9, "start": [0, 0, 0], "solution": [4, 1, 8],
        "clues": ["dance_card", "patient_card"],
        "wrong": "The handle gives a little, and then it doesn't.",
        "effect": {"gives": [{"type": "hare_mask", "count": 1}], "sets": ["mask_taken"], "sound": "safe_open",
                   "dialogue": "mask_taken"},
    },
}

# --------------------------------------------------------------------------------------------------------- papers


def listed(options):
    return "\n\n".join(f"{x['name']}{', ' + x['role'] if 'role' in x else ''}. {x['text']}" for x in options)


NOTES = {
    "invitation": {"title": "Invitation, New Year's Eve 1962", "pages": [
        "Director Leopold Quell requests the pleasure of your company at a masked ball.\n\nBallroom, upper floor, eight o'clock. "
        "Nobody is let in without a mask. The doorman is made of clockwork, and he makes no exceptions. Whoever comes without "
        "one will be lent one. We have a hare.",
        "At eleven o'clock: the Game of Three Questions.\n\nSomebody in a mask does a deed. The others find out who, with what and "
        "where. Whoever notices something writes it on a black slip and leaves the slip where it is, so that everybody has the "
        "same chance.\n\nAt a quarter to midnight: down to the great pool, all together.\n\n"
        "In pencil, underneath: The hare is in my safe. Q."]},
    "house_book": {"title": "House book: the Game of Three Questions", "pages": [
        "For the game the lights go out for one minute. Everybody keeps the same mask until midnight, and no slip may say which mask "
        "it was. That would be too easy.\n\nOne of the six does a deed. One of the six things is used for it, in one of the six "
        "rooms. Whoever knows all three goes to the Midnight Clock in the ballroom, turns the three brass rings, and says it aloud.",
        "Who\n\n" + listed(WHO[:3]), listed(WHO[3:]),
        "With what\n\n" + listed(TOOL[:3]), listed(TOOL[3:]),
        "Where\n\n" + listed(PLACE[:3]), listed(PLACE[3:])]},
    "dance_card": {"title": "Dance card of Adele Wimmer", "pages": [
        "1  Waltz: Dr. Tobler\n2  Polka: nobody, thank goodness\n3  Ländler: Herr Kern, bravely\n4  Foxtrot: Director Quell\n"
        "5  Waltz: my shoe broke",
        "Herr Quell never writes a number down. He told me during our dance how he manages. His safe opens with three numbers: "
        "first the number of our dance, then the two numbers on his card at the doctor's, from top to bottom.\n\nHe thought that "
        "was very clever. There is nothing in it, he said, but bills and a hare."]},
    "patient_card": {"title": "Patient's card: Leopold Quell, director", "pages": [
        "Sleeps badly. Worries about money.\n\nPrescribed:\nGlasses of wine a day: 1\nHours of sleep a night: 8\n\n"
        "He laughed when he saw the two numbers, and asked me never to change them. Dr. T."]},
    "spring_plan": {"title": "Plan of the old spring, 1891", "pages": [
        "Before there was a house, the spring came up in six places. Each of them was closed with a stone cap, and a shaft leads "
        "up from it to a room: the wine cellar, the surgery, the boiler room, the great pool, the laundry and the chapel.\n\nAs "
        "long as all six caps are shut, the spring stays where it belongs.",
        "In red ink: One is enough. Whoever opens one of them opens the house.\n\nUnderneath, in large, careful letters: One was "
        "opened. New Year's Eve, a quarter to twelve. I went down and shut it. It was too late. G."]},
    "washing_book": {"title": "Washing book", "pages": [
        "Monday: 41 bath robes, white.\nTuesday: the same 41. They keep coming back wet.\nWednesday: 1 apron, waxed, very large. "
        "In its pocket a key with a label, \"Bell tower\". I hung it on the hook at the far end, behind the sheets.\n"
        "Thursday: He came for the apron. He did not ask for the key. He must have a second one. He said thank you."]},
    "shoe_list": {"title": "A list, in large, careful letters", "pages": [
        "Lady's, red. The left one was in the pool. Found it after eleven days. Dry now.\nGentleman's, brown. New laces.\n"
        "Dancing shoes, silver. The heel is glued.\nPorter's boots. He says he does not need them. I polish them anyway.\n\n"
        "Forty-one pairs, and the boots. All dry.",
        "They are so cold when they get up. I carry them back to the water, because it is warm there.\n\nWhen somebody says who it "
        "was, they will want to go home. Then they will need their shoes.\n\nG."]},
}

# ------------------------------------------------------------------------------------------------------- dialogue

LAST = says("", "All over the house they lie down, one after the other. Only the mask stays on its feet.")
AT_THE_CLOCK = {"camera": "c1", "stage": {"jhon": [7.0, 9.4, -0.8], "christoph": [6.0, 9.4, -0.6], "guilty": [9.2, 7.4, 2.4]}}


def confession(who, *lines):
    """The guilty one speaks; the portrait is the picture of that person in the notebook."""
    spoken = [says(J, text) if speaker == J else {"who": who, "portrait": who, "text": text} for speaker, text in lines]
    return scene(says("", "The clock strikes twelve. This time it goes on. Between two mirrors somebody in a mask lets go of the wall."),
                 *spoken, LAST, **AT_THE_CLOCK)


IT = None      # whoever confesses

DIALOGUE = {
    # ------------------------------------------------------------------------------------------ on his own
    "upstairs": aside(
        says(J, "It works. One pump, and the lift remembers what it's for."),
        says(J, "All these doors. I'd better write things down."),
        says(J, "Christoph's sketchbook. A Christmas present, for drawing. It will have to do.")),
    # Instead of the two, when Christoph is with him the first time he comes up here
    "upstairs_together": scene(
        says(C, "All night the pipes down there asked me one thing. Who?"),
        says(J, "Who what?"),
        says(C, "Who opened the old spring. New Year's Eve 1962, at a masked ball, on purpose. And nobody has ever said who it was."),
        says(J, "And that is what keeps them up."),
        says(C, "It would keep me up.", "front"),
        says(C, "The guests wrote down what they saw. Black slips with a silver edge. They must be lying all over the house, "
                "downstairs too."),
        says(J, "I've walked past those all night. I thought they were bills."),
        says(C, "Better write it all down."),
        says(J, "In the sketchbook you gave me. I was going to draw mountains in it."),
        says(C, "They aren't going anywhere.", "front")),
    "call_4": scene(
        says(C, "Upper floor, good evening. Do you have a reservation?"),
        says(J, "Christoph! You can ring up here, too?"),
        says(C, "I've been through the whole list twice. There isn't much else to do down here. Jhon, do the pipes talk to you as well?"),
        says(J, "They hiss."),
        says(C, "They ask. All night, and always the same word. Who?", "front"),
        says(J, "Who what?"),
        says(C, "There's an old invitation floating in my spring. New Year's Eve 1962 was a masked ball, and at eleven they "
                "played a game. Somebody in a mask does a deed. The others find out who, with what and where."),
        says(C, "That night somebody did a real one. They opened the old spring, on purpose. And nobody has ever said who it was."),
        says(J, "And that is what keeps them up."),
        says(C, "It would keep me up.", "front"),
        says(C, "The guests wrote down what they saw. Black slips with a silver edge. They must be lying all over the house, "
                "downstairs too."),
        says(J, "I've walked past those all night. I thought they were bills."),
        says(C, "Read them. And write it all down."),
        says(J, "I have your sketchbook here. I was going to draw mountains in it."),
        says(C, "They aren't going anywhere. And Jhon? This can wait. I can wait too.", "front")),
    "mask_taken": aside(
        says(J, "A hare. Of all the animals in this house I get the one that runs away."),
        says(J, "Now the doorman at the ballroom will let me in.")),
    "tower_key": aside(
        says(J, "\"Bell tower\". That's the door in the chapel."),
        says(J, "And somebody behind me has just got out of the wash.")),
    "ballroom_enter": aside(
        says(J, "They came back up here to dance."),
        says(J, "The big clock has three brass rings. Who. With what. Where.")),
    "tower_enter": aside(
        says(J, "He lives here."),
        says(J, "All those shoes. He took them off so that they would stay dry.")),

    # ------------------------------------------------------------------------------------------- the accusation
    "accuse_wrong": aside(says(J, "Not quite. But a ring that lights up was right, and it stays lit.")),
    "confess_tobler": confession(
        "tobler",
        (IT, "The water closed every wound I ever showed it. I only wanted to see what it could do if there was more of it."),
        (J, "They hadn't asked for a doctor."),
        (IT, "Forty-one patients, and in sixty years not one of them has died. I called that a success."),
        (IT, "They are not well. I should like that to be written on the card.")),
    "confess_wimmer": confession(
        "wimmer",
        (IT, "I was twenty-three. It was the best night of my life, and at midnight they were going to turn on the lights."),
        (IT, "I opened the spring so that it wouldn't end."),
        (J, "It didn't."),
        (IT, "No. It turns out that is the worst thing a party can do.")),
    "confess_kern": confession(
        "kern",
        (IT, "Every season they left, and I stood at the door and held the umbrella. One winter I wanted them to stay."),
        (J, "You kept the log. You wrote everything down."),
        (IT, "Everything but one line. I left the pistol, the radio and a warm stove for whoever could read the gap."),
        (IT, "You took your time, sir. Thank you for coming.")),
    "confess_moser": confession(
        "moser",
        (IT, "They sent it all back. The broth, the char, the veal. Water, they said. Only water."),
        (IT, "So I gave them water."),
        (J, "You put the key on ice, so that he wouldn't find it. You left us the recipes."),
        (IT, "One cooks for whoever is left. Did you shut the door of the locker?")),
    "confess_quell": confession(
        "quell",
        (IT, "The house was finished. The insurance paid for water damage. I had read it twice."),
        (IT, "A wet cellar, I thought. One small scandal, and in the spring a new roof."),
        (J, "Forty-one people."),
        (IT, "I have been adding it up for sixty years. It never comes out.")),
    "confess_lenz": confession(
        "lenz",
        (IT, "There was a crack in the cable. I told the director, I told the doctor, I told the cook. They all had a ball to get to."),
        (IT, "After midnight forty-one people wanted to ride down. I thought, if the cellar is wet, they will stay upstairs."),
        (J, "Nobody rode."),
        (IT, "I mended it the next morning. It holds. You can trust it, you two.")),
    "truth_told": aside(
        says(J, "Listen. They're lying down. All of them.", "front"),
        says(J, "All but one.", "grave")),
    "truth_told_together": aside(
        says(C, "Forty-one. I counted the thuds.", "front"),
        says(J, "And that one?", "grave"),
        says(C, "That one isn't tired. Run, please.")),

    # ------------------------------------------------------------------------------------ with Christoph beside him
    "walk_corridor": aside(
        says(C, "I rang the front desk about my room. Now I can complain in person."),
        says(J, "Yours was the one with the spring.")),
    "room22_rest": scene(
        says("", "They sit down on the edge of the bed, side by side. Outside it has almost stopped snowing."),
        says(C, "The coffee is cold."),
        says(J, "It's been standing there since midnight."),
        says(C, "I've had worse. I've had the hotel's."),
        says(J, "I was afraid the whole time.", "front"),
        says(C, "So was I. Why do you think I kept ringing?", "front"),
        says(C, "Two more minutes. Then we go home."),
        says(J, "Two more minutes.", "front"),
        camera="c3", offstage=True),
    "walk_room14": aside(
        says(C, "Adele Wimmer. That was her diary in the reading room."),
        says(J, "She hung up the dress for the next ball."),
        says(C, "Then let's find out why there wasn't one.")),
    "walk_cardroom": aside(
        says(C, "Somebody does a deed, and everybody guesses until midnight. I'd have been in bed by ten."),
        says(J, "You'd have known it before the soup."),
        says(C, "And then in bed by ten.", "front")),
    "walk_ballroom": aside(
        says(C, "You still owe me a dance. From our wedding."),
        says(J, "I danced. You counted."),
        says(C, "Somebody has to.", "front")),
    "walk_direction": aside(
        says(C, "He owed money to his own piano tuner."),
        says(J, "Is that a motive?"),
        says(C, "In my family it would be.")),
    "walk_surgery": aside(
        says(C, "There's an eye chart. Bottom row, please."),
        says(J, "\"Do not drink the water.\""),
        says(C, "Excellent. You don't need glasses. I do.")),
    "walk_chapel": aside(
        says(C, "He lights them. One for each. Every night."),
        says(J, "And you told him he hums flat."),
        says(C, "I'll apologise.")),
    "walk_tower": aside(
        says(C, "Look at the corners of that bed. Somebody trained him, and trained him well."),
        says(J, "And he has kept their shoes dry for sixty years."),
        says(C, "Jhon, I don't think I'm angry with him any more.", "front")),
    "walk_laundry": aside(
        says(C, "I can only see feet."),
        says(J, "The ones in the ski boots are mine."),
        says(C, "Then whose are the ones next to them?")),
    "walk_winecellar": aside(
        says(C, "A 1959. That was a very good year."),
        says(J, "We are not stopping for the wine."),
        says(C, "I'm only reading the label. I'm on holiday.")),

    # ------------------------------------------------------------------------------- the platform, once the case is solved
    "start_car_quiet": scene(
        says(C, "An old motor with an old motor's temper. A minute and a half, if I'm polite to it."),
        says(J, "Nobody on the platform is getting up."),
        says(C, "They're asleep. I could get used to that.", "front"),
        says(C, "But one of them never lay down. Keep an eye on the door, Jhon.")),
    "finale_mask": aside(says(C, "There's the mask! Don't let it get near you!")),
    "finale_his_bell": aside(
        says(C, "That's his bell."),
        says(C, "Jhon! He isn't looking at you.", "front")),
    "finale_taken": aside(
        says(J, "He just picked up the mask and carried it out."),
        says(C, "He has been looking for the right one for sixty years.", "front")),

    # ------------------------------------------------------------------------------------------------------ the endings
    "end_peace": scene(
        says("", "The brake lets go. The car swings free of the platform, out over the snow."),
        says(C, "Listen."),
        says(J, "I don't hear anything."),
        says(C, "That's what I mean.", "front"),
        says(J, "I didn't find your ring, Christoph.", "grave"),
        says(C, "Then you'll have to ask me again."),
        says(J, "Now?", "front"),
        says(C, "I'm not busy.", "front"),
        camera="c3", stage={"jhon": [6.08, 8.9, E], "christoph": [6.8, 8.9, W]}),
    "end_midnight": scene(
        says("", "The car is ready. Next to its door, on the platform, stands a bronze bell."),
        says(J, "That's his."),
        says("", "Behind the winch somebody very tall is standing with his back to them. Without the bell he looks almost shy."),
        says(C, "Herr Glocke? When you hum. Is that because you're happy?"),
        says("", "For a while there is only the wind. Then he hums. Every note is right."),
        says(C, "I take it back. He was never flat. It was the bell.", "front"),
        says("", "The brake lets go. The car swings out over the snow, and the humming grows small behind them."),
        says(J, "Give me your hand. You said it came third.", "front"),
        says(C, "Jhon."),
        says(C, "Come here.", "front", jhon="hug", christoph="hug"),
        camera="c3", stage={"jhon": [6.3, 8.9, E], "christoph": [6.75, 8.9, W]}),
    "end_guests": scene(
        says("", "Two names in the guest book, one under the other. The ink is dry at once."),
        says("", "Then the lights go on. All of them, on every floor. And in the ballroom the gramophone jumps."),
        says(C, "That's not a waltz any more."),
        says(J, "That's salsa. Give me your hands."),
        says(C, "One, two, three. Five, six, seven. What happened to the four?"),
        says(J, "The four is for smiling.", "front"),
        says("", "Forty-three people dance salsa, and nobody treads on anybody's foot. One of them counts aloud.", jhon="hug",
             christoph="hug"),
        camera="c1", stage={"jhon": [6.8, 6.4, E], "christoph": [7.25, 6.4, W]}),
}

ENDINGS = {
    "peace": {"title": "The house is asleep", "dialogue": "end_peace", "text": [
        "Behind them the windows went dark one after the other, the way windows do when people have simply gone to bed.",
        "\"Water damage,\" said Christoph, when somebody asked about the hotel. \"But it has dried.\"",
        "On the second of January they stood in front of a jeweller's window. Christoph took the plainest one there was."]},
    "midnight": {"title": "Forty-one, and two", "dialogue": "end_midnight", "text": [
        "In the spring the two of them came back with flowers. Forty-one names stood in the chapel, and every handle in the house had "
        "been polished.",
        "On the platform stood a bronze bell, the wrong way up. Somebody had planted snowdrops in it.",
        "The ring stayed on. In the water too. Especially in the water."]},
    # The scene plays in the ballroom, whichever rooms he knows. dancers: who dances round the two of them
    "guests": {"title": "Permanent residents", "dialogue": "end_guests", "room": "ballroom", "text": [
        "On some nights the radio in the valley picks up salsa from a station that nobody can name.",
        "The guest book has a new entry under New Year's Eve: \"Water excellent. Staff attentive. We are staying.\"",
        "Breakfast is served until noon. Nobody has ever checked out."],
        "dancers": [
            {"type": "steeped_d", "pos": [4.6, 6.0], "yaw": 0.4}, {"type": "steeped_a", "pos": [5.1, 6.2], "yaw": 3.5},
            {"type": "steeped_c", "pos": [9.0, 7.0], "yaw": 2.0}, {"type": "steeped_d", "pos": [8.8, 7.5], "yaw": -1.1},
            {"type": "steeped_b", "pos": [6.2, 8.7], "yaw": -0.4}, {"type": "steeped_d", "pos": [6.7, 8.5], "yaw": 2.7},
            {"type": "steeped_a", "pos": [9.6, 4.9], "yaw": 1.4}, {"type": "steeped_d", "pos": [9.7, 5.4], "yaw": -1.7},
            {"type": "steeped_d", "pos": [6.4, 4.4], "yaw": 0.0}, {"type": "steeped_b", "pos": [6.9, 4.4], "yaw": 3.14},
            {"type": "steeped_d", "pos": [11.9, 6.6], "yaw": 2.2}, {"type": "steeped_a", "pos": [11.6, 7.0], "yaw": -0.9}]},
}

# Asked at the guest book in the lobby, one question after the other; both need a yes. The game is saved before the first
GUEST_BOOK = {"title": "Guest book", "questions": [
    {"text": "The guest book lies open, with a pen beside it. The page is headed \"Permanent residents\". Do you both want to sign?",
     "yes": {"label": "Take the pen"}, "no": {"label": "Leave it"}},
    {"text": "If you both sign, you stay in this house for good, and the night ends here. Your game is saved, and you can go on from "
             "before the book. Do you both want to stay?",
     "yes": {"label": "Yes, we both sign"}, "no": {"label": "No, we want to go home"}}]}
