# Restaurant builder game

A photo-real restaurant strategy game that runs in the browser. Design a dining room, build dishes, open the doors, and earn new mains, sauces, garnishes and plates by keeping guests happy.

## Play

Open `index.html` from any web server. There is nothing to build or install. From this folder:

    python3 -m http.server 8000

Then go to http://localhost:8000. Progress is saved in the browser you play in.

## What's where

| Folder or file | What it holds |
|---|---|
| `index.html`, `style.css`, `game.js` | The page, its look, and every screen |
| `food.js` | Mains, sauces, garnishes, plates, tastes and secret pairings |
| `rules.js` | Judging, service, guests, critics and events |
| `unlock.js` | What opens when, and how it is earned |
| `plates.js`, `layers.js` | Puts a dish together from its photographed layers |
| `rooms.js`, `room.js`, `data.js` | The dining rooms and their options |
| `img/`, `plates/`, `lay/` | The rendered pictures |
| `source/food/` | Blender (Python) sculpts for every dish, garnish, sauce and plate |
| `source/rooms/` | Blender (Python) scripts for the dining rooms |
| `source/pack/` | Turns the renders into the files the game loads |
| `tests/` | Play-through checks and balance simulations |

## Notes on the source

The scripts were written for Blender 5.3 as a Python module (`bpy`). They still use the folder paths of the workspace they were made in, so change those before running them. Full-size renders and downloaded textures are not included. The food scripts can recreate the renders.
