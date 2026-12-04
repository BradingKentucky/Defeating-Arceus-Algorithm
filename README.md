# Defeating-Arceus-Algorithm
A collection of three algorithms to find the best Pokémon team to defeat Arceus, aka the god of the Pokémon universe.

## Overiew
Computational Problem: there are alot of pokemon, and to shorten compute time we only work with black and white. The **inputs** for the algorthims are as follows:
- Pokemon (Including Attack, health, defense, type, weakeness, and speed)
- The attack of each pokemon is simplifed to one attack move. This attack move is ran through a damage calcuator which takes into thought randomness and the defender's health, weaknesses, and type

When the above inputs are put in, the algorithm run throughs TurnTaker's battle method. Which **outputs** the following:
- Defender's total health minus damage. Automatically changing the defender's health.
- After every battle, the pokemon obtain a score based off how well they did.

An optimal solution would be a team of three pokemon who can consistently beat Arceus with the fewest turns possible, while retaining the highest health against Arceus. The score is what tracks this.

## Team responsibilites
- Lucas: Making TurnTaker class and thrid algorthim. Readme.md, some dataset cleanup, and slides
- Canaan: Genetic Algorithm, slides
- Melisa: Brute Force, slides

## Algorithms used
1: Greedy Monte Carlo
- This algorithm goes through individual battles against Aresus. Each battle contains 1 pokemon, and each pokemon does n battles. The amount of wins in n is divided by n. If the result of that is 1, then the pokemon is added to the team. Once 3 pokemon are selected, the algorithm ends. The reasoning behind this is, if 3 pokemon have a 100% win rate against god, then the team will win in the fewest amount of turns regardless of pokemon due to the collective strength of 3 100% pokemons.

2: Genetic
- This algorithm evolves whole teams of 3 Pokemon instead of testing Pokemon one at a time. It starts with 50 random teams. Each team fights Arceus 10 times and gets a fitness score: wins are worth more the fewer turns they take, and losses are scored by how much of Arceus's HP was removed. The best teams are picked as parents (tournament selection of 3), combined (crossover) and randomly changed (mutation: a member is replaced or two members swap places), and the top 2 teams carry over unchanged. This repeats for up to 40 generations, or stops early if the best team doesn't improve for 15 generations.

3: Brute Force
- This algorithm checks every team of 3 Pokemon from a shortlist instead of guessing. It keeps the 30 Pokemon that deal the most damage before fainting, then tries all 4,060 teams of 3. Each team is scored with MinMax, where Arceus picks whichever target hurts us most for up to 6 turns, and teams that can not beat the top 10 are skipped early. The top 10 teams then fight 200 random battles in every attack order, and the one with the fastest wins and most remaining HP is chosen. It isn't guaranteed to be the best team, since it only searches the 30 shortlisted Pokemon.

## Running yourself
simply download the python files, and follow run instructions in RunningAlgos.md
make sure you have the following modules downloaded:

### Dependencies 
  
```random, pandas, math```

Install them with ```python -m pip install package-name```

## Sample Run
```
Python .\BruteForce.py
```
```
Loading pokemon...
Usable pokemon: 143
Checking every team...
Teams checked: 4060
Best team: ['Vanilluxe', 'Garbodor', 'Sawk']
Win rate: 100.0 %
Average turns to win: 1.0
BruteForce MinMax: ['Vanilluxe', 'Garbodor', 'Sawk'], Average score of team: -0.9331
```
## Results
Algorithms are evaluated based on the team's collective scores (all pokemon's individual scores are added together and divided by team number). Results for genetic can be found in results.txt, results for Greedy Monte Carlo are displayed in terminal after script is ran.

## Generative AI
ChatGPT was used in bug testing and advice on programming logic and why MinMan wasn't a good choice, Along with what algorithm it actually was, in the Monte Carlo Greedy Algorithm.
ChatGPT gave some advice on writing code

Claude AI was also used in debugging and coding help for the brute force algorithm. It help understand programming challenges that came up.

## Dataset
We'll get our data from the Kaggle dataset "ultimate-pokmon-dataset-2025"
Battles are based on the battle formula from https://bulbapedia.bulbagarden.net/wiki/Damage
Dataset for moves that pokemon can do is attained from: https://github.com/veekun/pokedex
