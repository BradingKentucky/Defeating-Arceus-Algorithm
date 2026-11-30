# Brute Force + MinMax algorithm for Defeating Arceus
# AI was used to help test run and debug

import random
import itertools
import pandas as pd
import TurnTaker

# settings
CANDIDATES = 30      # how many strong pokemon we keep
DEPTH = 6            # how many turns Arceus gets to pick his target
FINALISTS = 10       # how many teams we test with real battles
TRIALS = 200         # battles for each finalist
MAX_TURNS = 100      # longer than this counts as a loss
SAVE_RESULTS = False # change to True to add the answer to Results.txt


# makes a full health copy of a pokemon
def copy_pokemon(p):
    new = TurnTaker.pokemon.__new__(TurnTaker.pokemon)
    new.__dict__.update(p.__dict__)
    return new


# loads all the non legendary pokemon and Arceus
def load_pokemon():
    data = pd.read_csv("pokemon/pokemonB&W.csv")
    data = data[data["is_legendary"] == 0].copy()
    data["score"] = 0.0

    pokemon_list = {}
    for i in range(len(data)):
        row = data.iloc[i]
        try:
            p = TurnTaker.pokemon(row, 64)
        except ValueError:
            continue  # no moves found for this one
        if p.BestAttack is not None:
            pokemon_list[p.name] = p

    boss_data = pd.read_csv("pokemon/Arceus.csv")
    boss_data["score"] = 0.0
    boss = TurnTaker.pokemon(boss_data.iloc[0], 100)
    return pokemon_list, boss


# average damage of one attack (tested 200 times)
def average_damage(attacker, defender):
    total = 0
    for i in range(200):
        target = copy_pokemon(defender)
        total += attacker.Attack(target)
    return total / 200


# gives a number for how good a battle went
def battle_value(won, turns, damage_part, health_part):
    if won:
        return 1 + (MAX_TURNS - turns) / MAX_TURNS + 0.01 * health_part
    else:
        return damage_part


# minimax: Arceus (min) picks whichever target is worst for us
# alpha is the score we need to beat, used for pruning
def minimax(team, health, boss_health, turn, stats, alpha):
    health = health.copy()
    start_boss = stats["boss_hp"]

    # our turn: everyone alive attacks
    for i in range(len(team)):
        if health[i] > 0:
            boss_health -= stats["deal"][team[i]]
            if boss_health <= 0:
                left = 0
                total = 0
                for j in range(len(team)):
                    left += max(health[j], 0)
                    total += stats["hp"][team[j]]
                return battle_value(True, turn, 1.0, left / total)

    # Arceus turn
    alive = []
    for i in range(len(team)):
        if health[i] > 0:
            alive.append(i)

    # after DEPTH turns he just hits the first one alive
    if turn > DEPTH:
        alive = alive[:1]

    worst = float("inf")
    for i in alive:
        new_health = health.copy()
        new_health[i] -= stats["take"][team[i]]

        if max(new_health) <= 0 or turn >= MAX_TURNS:
            damage_part = (start_boss - boss_health) / start_boss
            value = battle_value(False, turn, damage_part, 0)
        else:
            value = minimax(team, new_health, boss_health, turn + 1, stats, alpha)

        worst = min(worst, value)
        if worst <= alpha:
            break  # this team can't make the top list
    return worst


# one real battle with random damage
def battle(team_names, pokemon_list, boss_template):
    team = []
    for name in team_names:
        team.append(copy_pokemon(pokemon_list[name]))
    boss = copy_pokemon(boss_template)

    total_health = 0
    for p in team:
        total_health += p.hp

    for turn in range(1, MAX_TURNS + 1):
        for p in team:
            if p.hp > 0:
                p.Attack(boss)
                if boss.hp <= 0:
                    left = 0
                    for member in team:
                        left += max(member.hp, 0)
                    value = battle_value(True, turn, 1.0, left / total_health)
                    return True, turn, value, team, boss

        for p in team:
            if p.hp > 0:
                boss.Attack(p)
                break

        everyone_fainted = True
        for p in team:
            if p.hp > 0:
                everyone_fainted = False
        if everyone_fainted:
            break

    damage_part = (boss_template.hp - boss.hp) / boss_template.hp
    return False, turn, damage_part, team, boss


def main():
    print("Loading pokemon...")
    pokemon_list, boss = load_pokemon()
    print("Usable pokemon:", len(pokemon_list))

    # step 1: find average damage for everyone
    stats = {"hp": {}, "deal": {}, "take": {}, "boss_hp": boss.hp}
    for name in pokemon_list:
        p = pokemon_list[name]
        stats["hp"][name] = p.hp
        stats["deal"][name] = average_damage(p, boss)
        stats["take"][name] = average_damage(boss, p)

    # step 2: keep the pokemon that do the most damage before fainting
    def rating(name):
        hits = MAX_TURNS
        if stats["take"][name] > 0:
            # round up
            hits = min(MAX_TURNS, -(-stats["hp"][name] // stats["take"][name]))
        total = min(boss.hp, stats["deal"][name] * hits)
        return (total, stats["deal"][name])

    best_pokemon = sorted(pokemon_list, key=rating, reverse=True)[:CANDIDATES]

    # step 3: brute force every team of 3
    print("Checking every team...")
    top_teams = []  # list of (value, team)
    count = 0
    for team in itertools.combinations(best_pokemon, 3):
        count += 1
        alpha = -1
        if len(top_teams) == FINALISTS:
            alpha = top_teams[-1][0]

        health = []
        for name in team:
            health.append(stats["hp"][name])

        value = minimax(team, health, boss.hp, 1, stats, alpha)

        if value > alpha:
            top_teams.append((value, team))
            top_teams.sort(reverse=True)
            top_teams = top_teams[:FINALISTS]
    print("Teams checked:", count)

    # step 4: test the best teams in every order
    best_team = None
    best_average = -1
    for value, team in top_teams:
        for order in itertools.permutations(team):
            total = 0
            for i in range(TRIALS):
                total += battle(order, pokemon_list, boss)[2]
            average = total / TRIALS
            if average > best_average:
                best_average = average
                best_team = list(order)

    # step 5: get the project score of the winner
    wins = 0
    win_turns = 0
    scores = [0, 0, 0]
    for i in range(500):
        won, turns, value, team, end_boss = battle(best_team, pokemon_list, boss)
        if won:
            wins += 1
            win_turns += turns
        for j in range(3):
            scores[j] += team[j].AdjustScore(end_boss, turns)

    team_score = sum(scores) / 3 / 500
    print("Best team:", best_team)
    print("Win rate:", wins / 500 * 100, "%")
    if wins > 0:
        print("Average turns to win:", win_turns / wins)

    line = f"BruteForce MinMax: {best_team}, Average score of team: {team_score:.4f}"
    print(line)

    if SAVE_RESULTS:
        with open("Results.txt", "a") as file:
            file.write("\n" + line)


random.seed(1)
main()
