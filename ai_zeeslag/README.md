# Base game edits
## AI interactebility
In order to make the AI comunicate with the game, we need a function that is called something like `fire(x:int,y:int)`, the function would need to return a bool for being a hit or not.

This function will be used by both the player and the AI behind the scenes.

## Gamemodes
The singleplayer methode will be changed to show 2 grids, `the grid of the player` and `the grid of shots made on the AI's grid`

The multiplayer mode will most likely be stripped from the game.

# Basic AI behavior
## AI imparements
The AI will have the same limitation as the player, all the AI will be able to see is, `it's own ships` and `the shots it took on the player`

## AI player learning
A way for the AI to gradualy learn where the player's ships will be placed is through a matrix, where every time the ai strikes a ship it will do `+1` in the square where it hit.

Eventualy building a map of **hotspots** of more common places where the player will put their ships.

## AI increased difficutlty
When it comes to the ai placing ships, the ai could also keep a matrix of where it most commonly placed it's own ships, and choose a place with the least times being used.
Making it difficult to predict where the ai will place it's ships.

for example:
- Player matrix:
```
[[0,0,1,2,1,0,0,1,1,1],
[0,0,0,1,0,0,0,0,0,0],
[0,0,0,2,1,1,1,0,0,0],
[0,0,0,1,0,0,1,0,0,0],
[0,0,1,1,1,0,2,1,0,0],
[0,0,0,0,1,0,1,0,0,0],
[0,0,0,0,1,0,1,0,0,0],
[0,0,0,0,1,0,0,0,0,0],
[0,0,1,1,2,1,0,0,0,0],
[0,0,0,0,1,0,0,0,1,1]]
```

Every round the AI gets a chance to discover more of the players behaviors.

## Usefull Algorithms
**MiniMax with pruning**

## AI-thinking Visibility
Visualize the confidence using collors, on the grid as the game goes allong.

Something like the following:

<img src="./images/confidence_matrix.png">


# Menu Interaction
## TODO:
- [ ] Change menu to have subclasses for each window mode, ex.
    ```python
    class Menu_dificulty_select(): pass
    class Menu_ship_select(): pass
    class Menu_player_select(): pass
    ```
- [x] Ship selector becomes it's own box, ex.
<br>
<p align="left">
    <img src="images/Ship select box.drawio.png">
</p>

- [x] Remove spinbox
- [x] Use Less difficulty levels
- [x] Fix bug with invisible buttons stil being clickable
- [x] Default ship button
- [x] Implementeren in main loop

# Main loop
## TODO:
- [x] Pass gamedata from menu window to game window
- [x] Make connection between ai-ai mode, and make it display in 1 window
- [x] Create a function an the ai window to retrun a screen object to

# AI
## TODO:
- [x] Make different difficulties