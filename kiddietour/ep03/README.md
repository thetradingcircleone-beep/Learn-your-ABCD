# KiddieTour – Special Episode: Elly's Magical Alphabet Kingdom 🌈🐘

A to Z story episode for ages 2–6. It runs **14:42** in 16:9 **1920×1080 at 30 fps**, with an English subtitle track.

| Deliverable | File |
|---|---|
| Finished episode (H.264 + AAC, soft English subtitles), sized for GitHub | [`output/KiddieTour_Ellys_Magical_Alphabet_Kingdom.mp4`](output/KiddieTour_Ellys_Magical_Alphabet_Kingdom.mp4) |
| Subtitles for YouTube upload | [`output/episode03.en.srt`](output/episode03.en.srt) |
| Timecoded shooting script (every line and action) | [`SCRIPT.md`](SCRIPT.md) |
| Source that rebuilds everything | `script.py`, `audio.py`, `render.py`, `props3.py`, `refs.py`, `elly_face.py` |

A higher-bitrate master (`KiddieTour_Ellys_Magical_Alphabet_Kingdom_MASTER.mp4`) is produced by the build. It is too large to commit to GitHub, so it is not in the repo.

## Story

1. **The golden envelope (0:00):** The KiddieTour logo appears, then Elly walks through her garden. She notices a glowing golden envelope under a magic tree, picks it up with her trunk and opens it. "Wow! A magical letter! I wonder who sent this to me!" Queen Lumi's invitation appears on screen and is read aloud. Elly calls her friends Rio, Mia, Leo and Gigi, and the title card appears.
2. **Rainbow portal (1:05):** A rainbow portal opens with golden sparkles. Elly says "Can you help me find all the letters from A to Z? Are you ready?" and there is a pause for the viewer. Everyone shouts "Let's go!" and hops through.
3. **Alphabet Kingdom (1:31):** The castle appears with an empty 26-slot alphabet bar. "Come on, little explorers! Let's find all the missing letters from A to Z!"
4. **26 letter worlds (1:52 – 13:11):** Each world is different (see `SCRIPT.md`). Every letter follows the same teaching loop:
   - The big **uppercase + lowercase** letter pops in. Elly asks "What letter is this?" and a "?" bubble gives the viewer a moment to guess.
   - Elly says the letter name and its sound: "It's B! B says buh!" X is taught honestly: "In xylophone, X says zzz!"
   - The object or animal appears. Elly says "B for Ball! Ball... Ball!", saying the word twice, slowly.
   - A close-up of the object doing something: the apple drops into Elly's trunk, the kitten pounces, the puppy runs, Elly sprays water, the fish swim, the kite flies, Leo roars, the baby bird hatches, Polly the parrot talks, the Queen sends a letter, the tiger jumps, the umbrella opens in the rain, the van drives, the watermelon is chopped, the xylophone plays, the yo-yo goes up and down, and the zebra dances.
   - A friend reacts in their own voice.
   - "Can you say Ball?" is followed by a **2.6 s countdown pause** for the viewer. Everyone answers, confetti bursts and Elly praises the viewer.
   - The letter flies up into its slot in the alphabet bar, so children see the alphabet fill up from A to Z.
5. **Finale (13:11):**
   - All 26 letters fly into an arc and a rainbow appears.
   - Queen Lumi thanks Elly, her friends and the viewer.
   - Elly says "Wow! We learned all the letters from A to Z! You were amazing, little explorers!"
   - Everyone dances and chants the alphabet A to Z, with each letter popping big as it is said.
   - The end screen reads **THANK YOU FOR LEARNING WITH KIDDIETOUR!** and **LIKE / SHARE / SUBSCRIBE**.

## How it is made

- **Elly:** This is the established KiddieTour Elly art (`assets/elly.png`), which is never redesigned.
  - **Blinking:** The eyelids are cut from inpainted skin around her eyes.
  - **Talking:** Her mouth opens either side of the trunk in 4 openness levels, driven frame by frame by the loudness of her recorded dialogue. Her mouth is closed during silences.
  - **Movement:** She also walks, hops, squashes and stretches, leans toward whoever is speaking, dances and waves.
- **Your pictures:**
  - The **playground, elephant and fish** pictures are used as the B, E and F worlds.
  - The **kitten, puppy and both fish** were cut out with background removal, so they move: the kitten pounces, the puppy runs and wags, and the fish swim.
  - The apple-tree picture was not used. Cutting the grey elephant out of it left a smudge, so the A orchard is drawn instead.
- **Other objects:** G–Z objects and characters (Queen Lumi, Polly the parrot, the tiger, the zebra and the rest) are soft-3D "clay" sprites drawn in code (`props3.py`). Rio, Mia, Leo and Gigi come from Episode 2.
- **Voices:** Neural TTS (Piper) with pitch and formant shifting gives each character their own voice: Elly, Rio, Mia, Leo, Gigi, Queen Lumi and Polly. "Everyone" lines are a five-voice chorus.
- **Music and sound:** The music is an original synthesized bed that changes key every ~50 s and ducks under every line. Synthesized SFX include meow, woof, roar, tweet, squawk, knock, pour, wind, rain, beep, chop, xylophone, yo-yo, magic portal, sparkles and cheers.
- **Text:** All on-screen letters and words are set in a real font (Fredoka), so spelling is always correct and never distorted.

## Honest limits

This is a **2.5D animation built from 2D art**. It is not a rigged 3D model rendered in a 3D package.
- Elly's trunk and legs are part of one image, so they cannot bend on their own. "Picking up with the trunk" is done by moving the object to her trunk tip.
- The lip-sync follows the loudness of the voice. It does not model individual mouth shapes for each sound (phonemes).
- The voices are text-to-speech, not voice actors. Letter names and sounds were written phonetically for the TTS but not checked by speech recognition, so **please listen to the letter-sound lines** (B "buh", F "fff", M "mmm", and so on) before publishing.
- The finale "song" is a rhythmic chant over the music. TTS cannot sing.

To reach a fully rigged, Pixar-style version, use this episode as the **animatic and timing master**. `SCRIPT.md` has every timing, the `.srt` has the dialogue, and `build/stem_*.wav` are separate dialogue, music and SFX stems.

## Prompt pack for AI 3D video tools

**Character sheet (generate once, then use as the reference everywhere):**
> Premium 3D animated preschool character reference sheet, clean studio background, soft cinematic lighting. ELLY: adorable baby elephant, soft grey-blue skin, big sparkling brown eyes, pink cheeks, small smile, large floppy ears with pink insides, short trunk, four short legs, small tail, wearing a blue frilled cap with a yellow-and-orange striped cone top. Show: front, side, back, three-quarter, happy, surprised, sad, laughing, mouth shapes A/E/O/M/F, walking and dancing poses. Identical design in every view.

**Per-letter scene template:**
> Premium 3D animated preschool cartoon, 16:9, Pixar-style lighting, vibrant colours. Use the attached Elly reference exactly; never change her face, cap, eyes, trunk, ears or proportions. World: {WORLD}. Wide establishing shot, then medium shot of Elly talking to camera, then a close-up of the {WORD} as it {ACTION}. Elly reacts with expressive face and natural trunk and ear motion, then celebrates and walks off toward the next adventure. Lip-sync to the supplied audio. No on-screen text (letters are added in post).

| Letter | World | Action |
|---|---|---|
| A Apple | red apple orchard | apple drops from the tree into Elly's trunk |
| B Ball | sunny playground | colourful ball bounces, Elly catches it |
| C Cat | cosy playroom | ginger kitten pounces on a ball of yarn |
| D Dog | flower garden | puppy runs to Elly wagging its tail |
| E Elephant | elephant forest | Elly sprays water from her trunk |
| F Fish | coral reef | blue and pink fish swim in circles |
| G Grapes | purple vineyard | Elly picks a bunch of grapes |
| H House | little village | door knocks, windows light up, chimney puffs |
| I Ice Cream | ice cream land | Elly holds an ice cream cone, hearts float |
| J Juice | juice shop | orange drops into a glass, juice splashes |
| K Kite | windy sky | rainbow kite loops on a string held by Elly's trunk |
| L Lion | golden savanna | friendly lion cub roars playfully |
| M Moon | moon world | moon glows, Elly floats in low gravity |
| N Nest | forest branch | baby bird hatches, mother bird flies in |
| O Orange | orange orchard | orange falls and rolls to Elly |
| P Parrot | jungle | colourful parrot flaps and says "Hello!" |
| Q Queen | castle courtyard | kind queen waves a wand and sends a letter |
| R Rainbow | clouds | Elly crosses a sparkling rainbow bridge |
| S Sun | sunflower garden | smiling sun beams brighter |
| T Tiger | tall-grass jungle | cute tiger cub jumps twice |
| U Umbrella | rainy park | umbrella opens over Elly in the rain |
| V Van | country road | magic van drives past, beep beep |
| W Watermelon | watermelon field | watermelon is chopped into slices to share |
| X Xylophone | music stage | mallets play a rainbow xylophone, notes float up |
| Y Yo-Yo | toy room | yo-yo spins up and down |
| Z Zebra | grassland | zebra and Elly dance together |

## Rebuild

```bash
pip install piper-tts "rembg[cpu]" opencv-python-headless soundfile scipy pillow numpy   # ffmpeg with librubberband required
# Piper voices (github.com/rhasspy/piper releases v0.0.2):
#   en-us-amy-low, en-us-ryan-medium, en-us-kathleen-low, en-gb-alan-low, en-us-lessac-medium
export KT_VOICES=/path/to/voices
python3 audio.py              # voices, SFX, music, timeline.json, mix + stems, .srt
python3 render.py prepare     # cut-outs, sprites, backgrounds
python3 render.py still 30 120 300   # preview stills (seconds)
python3 render.py video       # frames -> master mp4 + web mp4
python3 make_docs.py          # regenerate SCRIPT.md
```
