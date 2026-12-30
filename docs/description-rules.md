# Description rules

How this mod describes the pictures and cutscenes of Rhythm Heaven Megamix that have no words. Read it before writing or translating one. When each line of a cutscene is said: the kit's `docs/cutscenes.md`.

Taken from two mods by Rashad Naqeeb, both under the MIT license: the guide for describing pictures in Stormwatcher, and the description rules of Non-Visual Calculus. What only fits those games is left out, and what this game needs is added.

## Before writing

1. Search for the words first (`findtext`). Text in the picture that the game also has as text is read from the game.
2. Look at the picture itself, large and sharp: a screenshot, or the picture from the game's layout files (`layout/*.zlib`, `.bflim` inside). Zoom in on every part you name.
3. A picture from the files doesn't tell what the player sees now. Read in the game's code which parts are hidden, and when: often an animation of the screen shows and hides them (`mod/game/animations.py`).
4. Write only what you can see. What you can't make out is left out. Never fill it in from the name, a walkthrough or what you know of the game: the listener can't check it.
5. Find out what the player hasn't seen yet, and leave that out: on the map, all that is behind the clouds.

## Say it plainly

This comes before every other rule here.

- Say what is there, in ordinary words. A comparison makes a listener picture the wrong thing.
- A comparison may stay only when it gives a shape faster than plain words: "shaped like an L", "form a V". First try the plain word: rounded, pointed, curved, forked, striped.
- Things don't act or feel like people. A house isn't cheerful and a chimney doesn't poke. They stand, lie, hang, lean, stick out, lead up to.
- A person or creature can have an expression, a pose and an action, when the picture shows it: smiling, crouching, shouting.
- Plain adjectives: bright red, not blazing. Large, not enormous, unless it is.
- What it looks like, not what it means, what it is for or what happened before.
- Plain is not vague. Color, material, shape, number and place stay. Text gets shorter because decoration goes, not facts.
- This game is full of odd and funny pictures. Say exactly what is there, and let that be funny by itself. Don't explain the joke.

## Can the listener build it?

They put the picture together in their head, in the order you say it.

1. First the whole: what it is, its shape and rough size, and how its main parts sit together. No striking detail yet, and no mood.
2. Then the parts, in an order a hand could follow: top to bottom, bottom to top or front to back. Finish one part before the next.
3. Tie every part to one already named: on top of it, on its left side, in the middle. If you can't say where a detail is, leave it out.
4. One or two facts in a sentence.
5. Use the plainest name for a part. A rare word needs a few words of explanation, or a plainer word.

What comes first, for:

- A person or creature: what it is, its build and how it stands. Then the head, the body, the arms and legs.
- A scene: what happens and who is in it. Then where things are, then the light.
- A landscape or map: what covers the ground and how it is laid out. Then what stands on it.

## Form

- It starts with the thing itself: "A tall round tower", not "The picture shows a tower". No "seems to" or "we see".
- The first words may be a phrase. After that, full sentences, not all beginning the same way.
- Present tense.
- A picture's description stands alone. No "now", "still", "again" or "new", and nothing about another description. In a cutscene the lines follow each other, so there they may.
- The names the game shows players, read from the game in the language being played, never typed by hand. Who has no name yet is described: "a small figure with a big ball of pink hair". Never "sprite", "model" or "texture".
- Words painted in the picture that the game has nowhere as text: exactly as painted, in every language.
- No dashes, brackets or other marks that a screen reader says.

## How long

- An icon or a small thing: one or two sentences.
- A picture: two to six sentences. Say the ordinary things in one go, and give the space to what stands out.
- A cutscene: it need not be short, but a line that lasts longer than its picture makes the next ones late. Whether a scene can wait for a longer line is still to be found out.
- In a rhythm game, while it is played: a few words between two cues, or nothing. Speech covers the beat. Not tried yet.

A longer description has a setting to turn it off. The part the player needs, such as where they are, comes first and is always said.

## Pictures that change

Give each part that changes its own line, and choose the lines by the game's own value at the moment of speaking. Every line must be right whatever the others say: name the thing again, and don't begin with "it" or "this".

## Files

- The words go in the strings, one file for each picture: `data/strings/en/pictures/map.txt`. Notes at the top of the file tell a translator what the gaps are and which style to use.
- A cutscene goes in `cutscenes` next to `pictures`, one file each.
- Every language has the same files. A translation follows these rules too: it describes the picture, not the English sentence.
- When a line is said, or which lines, is in the code, once for all languages.

The map is the example: `mod/screens/world_map.py` and `pictures/map.txt`.

## Check it

1. Read the whole text as it will be spoken, in every state.
2. Look at the picture again, one sentence at a time. Is every word in it?
3. Let someone who can't see the picture listen, and ask what they imagine. Where that is wrong, change the words.
