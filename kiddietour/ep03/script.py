"""KiddieTour Episode 3 - Elly's Magical Alphabet Kingdom: the script as data.

Beat kinds
  ("L", who, text[, tts])  spoken line (who: elly rio mia leo gigi queen all)
  ("W", secs)              hold
  ("Q", secs)              answer pause for the viewer (countdown on screen)
  ("E", name, *args)       visual event at the current time
  ("S", sfx)               sound effect at the current time
"""

CAST = ['elly', 'rio', 'mia', 'leo', 'gigi']
NAMES = {'elly': 'Elly', 'rio': 'Rio', 'mia': 'Mia', 'leo': 'Leo', 'gigi': 'Gigi', 'queen': 'Queen Lumi', 'parrot': 'Polly',
         'all': 'Everyone'}

# letter, word, letter name (tts), sound (display), sound (tts), friend, friend line, action sfx, praise
LETTERS = [
    ('A', 'Apple', 'Ay', 'ah', 'aah', 'leo', "Crunch, crunch! A yummy red apple!", 'pop', "Amazing!"),
    ('B', 'Ball', 'Bee', 'buh', 'buh', 'rio', "Bounce, bounce! Catch the ball!", 'boing', "Great job!"),
    ('C', 'Cat', 'See', 'kuh', 'kuh', 'mia', "Meow! The kitten loves to play!", 'meow', "Wonderful!"),
    ('D', 'Dog', 'Dee', 'duh', 'duh', 'gigi', "Woof, woof! The puppy wags his tail!", 'woof', "Super!"),
    ('E', 'Elephant', 'Ee', 'eh', 'eh', 'leo', "Elly is an elephant too! Splash!", 'splash', "Yay! You did it!"),
    ('F', 'Fish', 'Eff', 'fff', 'fff', 'mia', "Swish, swish! The fish swim in the sea!", 'bubbles', "Fantastic!"),
    ('G', 'Grapes', 'Gee', 'guh', 'guh', 'gigi', "Purple grapes! Yum, yum!", 'pop', "Brilliant!"),
    ('H', 'House', 'Aitch', 'huh', 'huh', 'rio', "Knock, knock! What a pretty house!", 'knock', "Well done!"),
    ('I', 'Ice Cream', 'Eye', 'ih', 'ih', 'mia', "Ice cream! Cold and sweet! Mmm!", 'sparkle', "Amazing!"),
    ('J', 'Juice', 'Jay', 'juh', 'juh', 'leo', "Glug, glug! Fresh orange juice!", 'pour', "Great job!"),
    ('K', 'Kite', 'Kay', 'kuh', 'kuh', 'rio', "Whoosh! The kite flies up high!", 'wind', "Super!"),
    ('L', 'Lion', 'Ell', 'lll', 'lll', 'leo', "That's me! I'm a lion! Roar!", 'roar', "Wonderful!"),
    ('M', 'Moon', 'Em', 'mmm', 'mmm', 'gigi', "The moon is shining in the night sky!", 'magic', "Fantastic!"),
    ('N', 'Nest', 'En', 'nnn', 'nnn', 'mia', "Tweet, tweet! A baby bird in a cosy nest!", 'tweet', "Brilliant!"),
    ('O', 'Orange', 'Oh', 'aw', 'aw', 'leo', "Pick, pick! A round orange orange!", 'pop', "Well done!"),
    ('P', 'Parrot', 'Pee', 'puh', 'puh', 'parrot', "Hello! Hello! Polly wants to play!", 'squawk', "Amazing!"),
    ('Q', 'Queen', 'Cue', 'kwuh', 'kwuh', 'queen', "Hello, Elly! Here is a magic letter for you!", 'chime', "Great job!"),
    ('R', 'Rainbow', 'Are', 'rrr', 'rrr', 'gigi', "Let's walk across the rainbow bridge!", 'magic', "Super!"),
    ('S', 'Sun', 'Ess', 'sss', 'sss', 'rio', "The sun is big and bright and warm!", 'sparkle', "Wonderful!"),
    ('T', 'Tiger', 'Tee', 'tuh', 'tuh', 'leo', "Jump, tiger, jump! Hee hee!", 'boing', "Fantastic!"),
    ('U', 'Umbrella', 'You', 'uh', 'uh', 'mia', "Pitter patter, rain! Open the umbrella!", 'rain', "Brilliant!"),
    ('V', 'Van', 'Vee', 'vvv', 'vvv', 'rio', "Beep, beep! All aboard the magic van!", 'beep', "Well done!"),
    ('W', 'Watermelon', 'Double you', 'wuh', 'wuh', 'gigi', "Chop! Let's share the watermelon!", 'chop', "Amazing!"),
    ('X', 'Xylophone', 'Ex', 'zzz', 'zzz', 'mia', "Ding, ding, ding! Let's make music!", 'xylo', "Great job!"),
    ('Y', 'Yo-Yo', 'Why', 'yuh', 'yuh', 'rio', "Up and down! Up and down goes the yo-yo!", 'yoyo', "Super!"),
    ('Z', 'Zebra', 'Zee', 'zzz', 'zzz', 'leo', "Let's dance with the zebra! Hooray!", 'cheer', "You did it! Hooray!"),
]

QUESTIONS = ["Look! A magic letter! What letter is this?", "Ooh! What letter can you see?",
             "Look up there! Do you know this letter?", "What letter is this, little explorer?"]

WTTS = {'Yo-Yo': 'Yo yo', 'Ice Cream': 'Ice cream'}


def _w(word):
    return WTTS.get(word, word)


def letter_scene(i, row):
    L, word, lname, snd, snd_tts, friend, fline, sfx, praise = row
    tw = _w(word)
    q = QUESTIONS[i % len(QUESTIONS)]
    # the "sound" line: X is special (xylophone starts with a z sound)
    if L == 'X':
        sound = [("L", "elly", "It's X! In xylophone, X says zzz!", "It's Ex! In xylophone, Ex says zzz!")]
    else:
        sound = [("L", "elly", f"It's {L}! {L} says {snd}!", f"It's {lname}! {lname} says, {snd_tts}!")]
    who_f = friend if friend in CAST else 'elly'
    b = [("E", "arrive"), ("S", "whoosh"), ("W", 1.0),
         ("E", "letter"), ("S", "magic"), ("W", 0.7),
         ("L", "elly", q), ("E", "think"), ("W", 1.2)]
    b += sound
    b += [("E", "obj"), ("S", "pop"), ("W", 0.8),
          ("E", "word"), ("S", "sparkle"),
          ("L", "elly", f"{L} for {word}! {word}... {word}!", f"{lname} for {tw}! {tw}. {tw}!"),
          ("E", "action"), ("S", sfx)]
    if friend == 'parrot':
        b += [("L", "parrot", fline)]
    elif friend == 'queen':
        b += [("L", "queen", fline)]
    else:
        b += [("L", who_f, fline)]
    b += [("L", "elly", f"Can you say {word}?", f"Can you say {tw}?"), ("Q", 2.6),
          ("E", "cheer"), ("S", "ding"), ("L", "all", f"{word}!", f"{tw}!"),
          ("E", "confetti"), ("E", "jump", "all"), ("S", "cheer"),
          ("L", "elly", praise),
          ("E", "collect"), ("S", "collect"), ("W", 1.3),
          ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]
    return dict(id=f'L{L}', letter=L, word=word, friend=friend, beats=b)


SCENES = [
    dict(id='intro', beats=[
        ("E", "logo_in"), ("S", "logo"), ("W", 5.0), ("E", "logo_out"), ("W", 0.6),
        ("E", "walk"), ("S", "birds"), ("W", 2.6),
        ("L", "elly", "Hello, my little explorers! Welcome to KiddieTour!"),
        ("L", "elly", "What a beautiful morning in my garden!"), ("W", 0.4),
        ("E", "glow"), ("S", "magic"), ("W", 1.4),
        ("E", "notice"), ("L", "elly", "Ooh! What is that? Something is glowing!"), ("W", 0.4),
        ("E", "pickup"), ("S", "boing"), ("W", 1.6),
        ("E", "open"), ("S", "sparkle"), ("W", 1.0),
        ("E", "surprise"), ("L", "elly", "Wow! A magical letter! I wonder who sent this to me!"), ("W", 0.5),
        ("E", "read"), ("S", "chime"),
        ("L", "queen", "Dear Elly! The Alphabet Kingdom has lost all its letters!"),
        ("L", "queen", "Please help us find A to Z, before the magical rainbow disappears!"), ("W", 0.4),
        ("E", "letter_away"), ("S", "whoosh"),
        ("L", "elly", "Oh no! The letters are lost? I must help!", "Oh no! The letters are lost? I must help!"),
        ("S", "trumpet"), ("L", "elly", "Friends! Come quickly!"), ("W", 0.4),
        ("E", "enter", "rio"), ("S", "boing"), ("W", 1.2), ("L", "rio", "We're here, Elly!"),
        ("E", "enter", "mia"), ("S", "boing"), ("W", 1.2), ("L", "mia", "Hello! I'm Mia!"),
        ("E", "enter", "leo"), ("S", "roar"), ("W", 1.4), ("L", "leo", "And I'm Leo! Roar!"),
        ("E", "enter", "gigi"), ("S", "boing"), ("W", 1.2), ("L", "gigi", "Gigi is ready too! Hee hee!"),
        ("W", 0.3), ("E", "title"), ("S", "chime"), ("W", 5.0),
        ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]),

    dict(id='portal', beats=[
        ("W", 1.0), ("E", "portal"), ("S", "portal"), ("W", 2.6),
        ("E", "point", "elly"), ("L", "elly", "Look! A magical rainbow portal!"),
        ("L", "gigi", "Ooh, it's sparkly!"),
        ("L", "elly", "Today, we are going on a magical adventure!"),
        ("L", "elly", "Can you help me find all the letters from A to Z?"), ("W", 0.3),
        ("L", "elly", "Are you ready?"), ("Q", 2.0),
        ("L", "all", "Let's go!"), ("S", "trumpet"),
        ("E", "jump_in"), ("S", "whoosh"), ("W", 2.8), ("S", "magic"),
        ("E", "transition"), ("W", 1.0)]),

    dict(id='kingdom', beats=[
        ("W", 1.0), ("E", "arrive"), ("S", "whoosh"), ("W", 2.0),
        ("L", "elly", "Wow! This is the Alphabet Kingdom!"),
        ("L", "mia", "But look! The letters are all gone!"),
        ("E", "slots"), ("S", "chime"), ("W", 1.0),
        ("L", "rio", "We have twenty-six letters to find!"),
        ("L", "elly", "Come on, little explorers! Let's find all the missing letters from A to Z!"),
        ("E", "jump", "all"), ("S", "cheer"), ("W", 1.4),
        ("E", "transition"), ("S", "whoosh"), ("W", 1.0)]),
] + [letter_scene(i, r) for i, r in enumerate(LETTERS)] + [
    dict(id='finale', beats=[
        ("W", 1.0), ("E", "arrive"), ("S", "whoosh"), ("W", 2.0),
        ("L", "elly", "We found them all! Every letter, from A to Z!"), ("W", 0.4),
        ("E", "fly"), ("S", "magic"), ("W", 3.2),
        ("E", "rainbow"), ("S", "portal"), ("W", 2.0),
        ("E", "queen_in"), ("S", "chime"), ("W", 1.6),
        ("L", "queen", "Thank you, Elly! Thank you, friends! The Alphabet Kingdom is magical again!"),
        ("L", "queen", "And thank you, little explorers! You were wonderful!"), ("W", 0.4),
        ("L", "elly", "Wow! We learned all the letters from A to Z! You were amazing, little explorers!"),
        ("W", 0.3), ("E", "dance"), ("S", "cheer"),
        ("L", "elly", "Let's do the alphabet dance together!"), ("W", 0.4),
        ("E", "song")]
        + [x for row in LETTERS for x in (("E", "abc", row[0]), ("L", "all", row[0] + "!", row[2] + "!"), ("W", 0.05))]
        + [("E", "confetti"), ("S", "cheer"),
           ("L", "all", "Now I know my A B Cs! Hooray!", "Now I know my, Ay, Bee, Sees! Hooray!"), ("W", 1.0),
           ("L", "mia", "Thank you for learning with us!"),
           ("L", "elly", "See you next time, little explorers! Bye-bye!"), ("E", "wave"), ("S", "trumpet"),
           ("L", "all", "Bye-bye!", "Bye bye!"), ("W", 0.8),
           ("E", "endcard"), ("S", "logo"), ("E", "confetti"), ("W", 9.0)]),
]
