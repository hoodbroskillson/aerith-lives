# Aerith Lives

A custom PlayStation BIOS that lets Cloud save Aerith in Final Fantasy VII. The game discs are not modified.

The BIOS watches for a handful of scenes as the game loads them into memory, then rewrites them there. Cloud gets to the altar in time, Aerith stays in your party, and the story on discs 2 and 3 follows from that.

## Play

You need your own copy of the USA version (discs 1, 2 and 3) and an emulator that runs a real BIOS file. It was tested in DuckStation.

1. Download [`aerith-lives.bin`](aerith-lives.bin) and put it in the emulator's BIOS folder.
2. Select it as the BIOS for your console region. A warning that the BIOS is unknown is expected.
3. Turn **fast boot off**.
4. Start a new game. Swap discs when the game asks.

Save to the memory card in more than one slot. Save states can break if you change BIOS files later.

A save from after Aerith's original death will show the new lines, but she will not be in that party.

## What changes (spoilers)

- **Disc 1:** Cloud stops Sephiroth at the altar. Aerith stays in the party.
- **Disc 2:** the others talk about her as alive, and she speaks in several scenes.
- **Disc 3:** she can join the teams for the final battle. Then she goes ahead to help Holy, which is why the untouched ending film still makes sense.

## What has been tested

In DuckStation 0.1-11752, with this file:

- a memory card save made after the rescue loads, with Aerith in the party
- the swap to disc 2 works, and the game carries on

In DuckStation, with a test build that starts just before the altar: the rescue, the boss fight, the end of disc 1 and saving.

In our own test emulator, with test builds that jump straight to a scene: most changed scenes, and the last battles through to the ending with a boosted party. A few reworded lines have not been seen on screen, including some optional talks on the airship.

**Not tested:** a full playthrough, a real console, other emulators, or other versions of the game. If something breaks, please open an issue and name the scene.

## Known limits

- Some scenes have no model of Aerith on the disc (the airship, the crater). She speaks there without being seen.
- The films are untouched, so she is missing from group shots.

## How it works

The BIOS handles every interrupt, including the one at each screen refresh. This one runs a small routine at that point. It checks which scene is loaded, checks that the scene in memory is the expected one, and copies in the new lines and script commands. Scenes it doesn't recognise are left alone.

It also clears the instruction cache at each refresh. The game swaps code in and out of memory without doing so, and with OpenBIOS that caused a crash in the final battle.

## Build it yourself

You need Python 3.9 or later and your own disc 1 as a `.bin` image.

```sh
./build.sh "Final Fantasy VII (USA) (Disc 1).bin"
```

This should give a file identical to the one here:

```
SHA-256 1da2e367640c496a5f0d0e3e8419f3e60586f332914727a2625d51b9a15fad0c
```

The new story is in [`src/alive.py`](src/alive.py) and [`src/rescue.py`](src/rescue.py). The patching routine is in [`src/build.py`](src/build.py).

## What is and isn't in here

There are no game files, no Sony BIOS code, and no screenshots, music or video from the game. The BIOS is [OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios), an open-source replacement from the PCSX-Redux project.

The dialogue is new writing. The patch stores only bytes that differ from the game, and `src/check.py` lists anything in it that also appears in the original scenes: short script commands and everyday phrases such as "the White Materia".

People have saved Aerith before, with cheat codes and mods. This is another way to do it.

## Licence

MIT, see [LICENSE](LICENSE). OpenBIOS is MIT too, see [OPENBIOS-LICENSE.txt](OPENBIOS-LICENSE.txt).

This is an unofficial fan project, not connected to Square Enix or Sony. Final Fantasy VII and its characters belong to Square Enix.
