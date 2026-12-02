import pandas as pd
import TurnTaker

pokemon=pd.read_csv("pokemon/pokemonB&W.csv")
#removed legeadnry pokemone. Vicinti's whole gimmick is he always wins
pokemon = pokemon[pokemon["is_legendary"] == 0].copy()

#adds another collumn that algorthim will use to determine which pokemon is better than others.
# at first its zero, but will get filled
# as soon as boss is defeated, algo should end

pokemon["score"] = 0.0 #Score it determined by taking pokemon health at end of a battle and dividing it by the product of boss health and turns

boss=pd.read_csv("pokemon/Arceus.csv")

#add the boss
Arceus=TurnTaker.pokemon(boss.loc[boss["name"] == "Arceus"].iloc[0], 100)

#now we run the whole thing till we get best team. Monte Carlo Style.
TRIALS = 100
TARGET_RATE = 1.0
move = 1
win = 0
Teams = {}
# Starting Trio will be starters
Snivy = TurnTaker.pokemon(pokemon.loc[pokemon["name"] == "Snivy"].iloc[0], 1)
Tepig = TurnTaker.pokemon(pokemon.loc[pokemon["name"] == "Tepig"].iloc[0], 1)
Oshawott  = TurnTaker.pokemon(pokemon.loc[pokemon["name"] == "Oshawott"].iloc[0], 1)
Team1 = [Snivy,Tepig,Oshawott]
best_team_names = None
best_rate = -1.0
best_three = []
best_score =[]
while win != 3:
    battleWin = 0
    team_hp = Team1[0].hp

    for _ in range(TRIALS):
        # Reset HP for each trial.
        Team1[0].hp = team_hp
        Arceus.hp = 120
        print("Starting:", [(member.name, member.hp) for member in Team1])

        while Arceus.hp > 0 and Team1[0].hp > 0:
            Team1[0].Attack(Arceus)

            # Arceus attacks if it's still alive.
            if Arceus.hp > 0 and Team1[0].hp > 0:
                Arceus.Attack(Team1[0])

        if Arceus.hp <= 0:
            print(
                f"Trial battle: Arceus HP={Arceus.hp}, "
                f"team HP={[member.hp for member in Team1]}, "
                f"wins so far={battleWin}"
            )
            battleWin += 1
    rate = battleWin / TRIALS
    members = (Team1[0].name,)
    Teams[members] = rate
    score = Team1[0].AdjustScore(Arceus,turn=move)

    print(f"Battles counted as wins: {battleWin} out of {TRIALS}")
    print(f"Pokémon {members[0]} win rate: {rate:.1%}")
    print(f"score: {score}")

    if rate > best_rate:
        best_rate = rate
        best_team_names = members
    # Use the win rate as the Pokémon's heuristic score.
    #Team1[0].score = rate
    #commented out since rate is 100%
    #pokemon.loc[pokemon["name"] == Team1[0].name, "score"] = rate

    if rate >= TARGET_RATE:
        win = win+1
        best_team_names = members
        best_rate = rate
        best_three.append(Team1[0].name)
        best_score.append(score)
        print("Target win rate reached.")

    best_of_best = (
        pokemon.sort_values(by="score", ascending=False)
        .reset_index(drop=True)
    )
    tested_teams = {frozenset(team) for team in Teams}

    chosen_row = None

    # Find the highest-ranked untested Pokémon.
    for i in range(len(best_of_best)):
        row = best_of_best.iloc[i]
        pokemon_name = row["name"]

        if frozenset([pokemon_name]) not in tested_teams:
            chosen_row = row
            break

    if chosen_row is None:
        print("No untested Pokémon remain.")
        break

    Team1 = [TurnTaker.pokemon(chosen_row, 64)]

print(f"\nBest Pokémon Team found: {best_three}")
print(f"\nAverage Score {best_score}")
print(f"Win rate: {best_rate:.1%}")

