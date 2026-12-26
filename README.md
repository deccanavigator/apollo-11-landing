# Apollo 11 from the ground

An interactive 3D simulation of the last four minutes of the Apollo 11 landing, as someone standing on the Moon would have seen it. English and Spanish.

**[Open the simulation](https://deccanavigator.github.io/apollo-11-landing/)** · [En español](https://deccanavigator.github.io/apollo-11-landing/#es)

![The Eagle descending over the Sea of Tranquility](docs/screenshot.jpg)

- **Six views:** three from the surface, one flying alongside, the cabin, and the original film side by side with the simulation.
- **Real terrain:** relief and rocks from Lunar Reconnaissance Orbiter data.
- **Original film and radio:** in sync with the simulation, with captions.
- **Fly it yourself:** you control tilt and descent rate, as in the final phase of the real landing.

## Run it

It is a static page with no build step. It loads its data with `fetch`, so it needs a web server, not a double click:

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000>. Add `#es` to the address for Spanish or `#en` for English.

## Controls

| Action | Control |
|---|---|
| Look around, zoom | Drag; scroll or pinch |
| Follow the craft again | Double click, or `C` |
| Change view | `1` to `6` |
| Play or pause | Space |
| Flying: tilt | Arrow keys, or the on-screen stick |
| Flying: descent rate | `W` and `S` |
| Flying: turn | `A` and `D` |

## What is measured and what is not

- **Measured:** the position from 102:43:09 to 102:45:01, by matching the film to the terrain; the craft's turns from the start of the recording to 102:45:01.
- **From call-outs:** the rest of the descent follows the readings Aldrin gave by radio.
- **Estimated:** the exact heading, engine power, thruster firings and part of the fuel curve.
- **Invented:** small stones, craters under one metre, and craters outside the photographed strip.

The measured altitude comes out about 6 m below the one Aldrin called out. The cause is unknown. The in-page notes have more detail.

## Files

- `index.html`: the whole simulation (markup, styles and code).
- `relieve-*.png`: height maps, 16 bits split across the red and green channels.
- `tools/`: the Python scripts that produced the terrain and the trajectory. They are kept as a record, not as a polished pipeline; see [tools/README.md](tools/README.md).

## License

The code is under the [MIT License](LICENSE). The NASA and LROC material keeps its own terms; sources and credits are in [CREDITS.md](CREDITS.md).
