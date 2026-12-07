"""Writes SCRIPT.md (timecoded shooting script) from build/timeline.json."""
import json, os
from script import NAMES, LETTERS

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, 'build', 'timeline.json')))
WORLD = {'A': 'red apple orchard', 'B': 'playground (your playground picture)', 'C': 'cosy playroom with the kitten (your kitten picture)',
         'D': 'flower garden with the puppy (your puppy picture)', 'E': 'elephant forest (your elephant picture)',
         'F': 'underwater coral reef (your fish picture)', 'G': 'purple grape vineyard', 'H': 'little village',
         'I': 'ice cream land', 'J': 'juice shop', 'K': 'windy kite sky', 'L': 'golden savanna', 'M': 'moon world at night',
         'N': 'forest branch with a nest', 'O': 'orange orchard', 'P': 'jungle', 'Q': "the Queen's castle courtyard",
         'R': 'rainbow bridge in the clouds', 'S': 'sunflower garden', 'T': 'tall-grass jungle', 'U': 'rainy park',
         'V': 'country road', 'W': 'watermelon field', 'X': 'music stage', 'Y': 'toy room', 'Z': 'grassland'}
TITLES = {'intro': 'Scene 1 - The Golden Envelope + Friends', 'portal': 'Scene 2 - The Rainbow Portal',
          'kingdom': 'Scene 3 - Welcome to the Alphabet Kingdom', 'finale': 'Final Scene - The Kingdom Is Magical Again'}
for i, r in enumerate(LETTERS):
    TITLES['L' + r[0]] = f'Scene {4 + i} - {r[0]} for {r[1]} ({WORLD[r[0]]})'
ACTION = {
    'logo_in': 'KiddieTour logo bounces in', 'logo_out': 'Logo flies away', 'walk': 'Elly walks through the garden',
    'glow': 'A golden envelope glows under the magic tree', 'notice': 'Elly notices it and walks over',
    'pickup': 'Elly bends and picks it up with her trunk', 'open': 'Envelope opens with sparkles; camera pushes in',
    'surprise': 'Elly jumps with surprise', 'read': 'The invitation letter appears on screen', 'letter_away': 'Letter flies away',
    'enter': 'enters with a name label', 'title': 'Title card', 'transition': 'Rainbow iris wipe',
    'portal': 'A rainbow portal opens with golden sparkles', 'point': 'jumps and points', 'jump_in': 'Everyone hops through the portal',
    'arrive': 'Characters walk in', 'slots': 'Alphabet bar appears with 26 empty slots', 'jump': 'happy jump',
    'letter': 'Big uppercase + lowercase letter pops in', 'think': '"?" thought bubble (viewer guesses)',
    'obj': 'Object/animal appears', 'word': 'Word bounces in under the letter', 'action': 'Close-up action',
    'cheer': 'Letter glows', 'confetti': 'Confetti', 'collect': 'Letter flies into its slot in the alphabet bar',
    'fly': 'All 26 letters fly up into an arc', 'rainbow': 'Rainbow appears behind the letters', 'queen_in': 'Queen Lumi appears',
    'dance': 'Everyone dances', 'song': 'A-to-Z chant begins', 'abc': 'Letter pops big', 'wave': 'Everyone waves',
    'endcard': 'End screen: THANK YOU FOR LEARNING WITH KIDDIETOUR! / LIKE - SHARE - SUBSCRIBE'}


def tc(x):
    s = int(round(x * 10)); m, r = divmod(s, 600)
    return f'{m}:{r / 10:04.1f}'


out = ["# KiddieTour - Elly's Magical Alphabet Kingdom - Timecoded Script", '',
       f'Runtime **{tc(TL["total"])}**. Generated from `build/timeline.json`, the same timeline that drives the render.', '']
for sc in TL['scenes']:
    out += [f'## {TITLES[sc["id"]]}  `{tc(sc["t0"])} - {tc(sc["t1"])}`', '', '| Time | Who | Line / Action |', '|---|---|---|']
    rows = []
    for L in TL['lines']:
        if L['scene'] == sc['id']:
            rows.append((L['t0'], f'**{NAMES[L["who"]]}**', f'"{L["text"]}"'))
    for e in TL['events']:
        if e['scene'] == sc['id'] and e['name'] not in ('abc',):
            arg = ' '.join(map(str, e['args']))
            who = NAMES.get(arg, '')
            rows.append((e['t'] - 0.001, who or '-', f'*{ACTION.get(e["name"], e["name"])}*'))
    for p in TL['pauses']:
        if p['scene'] == sc['id']:
            rows.append((p['t0'], '-', f'*Pause {p["t1"] - p["t0"]:.1f}s for viewers to answer (countdown)*'))
    for t, w, x in sorted(rows):
        out.append(f'| {tc(max(0, t))} | {w} | {x} |')
    out.append('')
open(os.path.join(HERE, 'SCRIPT.md'), 'w').write('\n'.join(out))
print('SCRIPT.md written')
