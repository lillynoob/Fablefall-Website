from game.player import Player
from game.turn_manager import TurnManager
from game.player_actions import player_actions

from cards.core.card import Card
from cards.characters.ozzie import Ozzie


# --------------------------------------------------
# A simple test card so we don't need to create
# permanent character classes just for testing.
# --------------------------------------------------

class TestCard(Card):

    def __init__(self, name, hp, atk, direction):
        self._name = name

        super().__init__(
            ink_cost=0,
            hp=hp,
            atk=atk,
            direction=direction
        )

    @property
    def name(self):
        return self._name


# --------------------------------------------------
# Match setup helpers
# --------------------------------------------------

def create_match():

    player1 = Player("Player 1", [])
    player2 = Player("Player 2", [])

    turn_manager = TurnManager([player1, player2])

    player1.actions_remaining = 3
    player2.actions_remaining = 3

    return turn_manager, player1, player2


def deploy_card(turn_manager, player, card, row, column):

    player.played_cards.append(card)

    turn_manager.boardManager.place_card(
        player, card, row, column
    )


def print_board(player):

    print(f"\n{player.name}'s Board:")

    for row_index, row in enumerate(player.board):
        print(f"Row {row_index}: ", end="")

        for card in row:
            if card is None:
                print("[ EMPTY ]", end=" ")
            else:
                print(
                    f"[{card.name}: {card.hp} HP]",
                    end=" "
                )

        print()

    print()


def attack(turn_manager, player, attacker, target=None):

    print(f"\n{attacker.name} attacks!")

    success = turn_manager.perform_action(
        player,
        player_actions.ATTACK,
        attacker,
        target
    )

    if success:
        print("Attack successful!")
    else:
        print("Attack failed!")

    print(f"Actions remaining: {player.actions_remaining}")


# --------------------------------------------------
# TEST 1: STRAIGHT
# --------------------------------------------------

def test_straight():

    print("\n========== STRAIGHT TEST ==========")

    tm, p1, p2 = create_match()

    attacker = TestCard("Straight Attacker", 4, 2, "STRAIGHT")

    front_enemy = TestCard("Front Guard", 3, 1, "STRAIGHT")
    back_enemy = TestCard("Back Guard", 3, 1, "STRAIGHT")

    deploy_card(tm, p1, attacker, 0, 1)

    deploy_card(tm, p2, front_enemy, 0, 1)
    deploy_card(tm, p2, back_enemy, 1, 1)

    print_board(p2)

    attack(tm, p1, attacker)

    print_board(p2)


# --------------------------------------------------
# TEST 2: DIAGONAL
# --------------------------------------------------

def test_diagonal():

    print("\n========== DIAGONAL TEST ==========")

    tm, p1, p2 = create_match()

    attacker = TestCard("Diagonal Attacker", 4, 2, "DIAGONAL")

    left_enemy = TestCard("Left Guard", 3, 1, "STRAIGHT")
    right_enemy = TestCard("Right Guard", 3, 1, "STRAIGHT")

    deploy_card(tm, p1, attacker, 0, 1)

    deploy_card(tm, p2, left_enemy, 0, 0)
    deploy_card(tm, p2, right_enemy, 1, 2)

    print_board(p2)

    attack(tm, p1, attacker)

    print_board(p2)


# --------------------------------------------------
# TEST 3: THREE-WAY
# --------------------------------------------------

def test_three_way():

    print("\n========== THREE-WAY TEST ==========")

    tm, p1, p2 = create_match()

    attacker = TestCard("Three-Way Attacker", 5, 2, "THREE_WAY")

    enemy1 = TestCard("Left Enemy", 4, 1, "STRAIGHT")
    enemy2 = TestCard("Middle Enemy", 4, 1, "STRAIGHT")
    enemy3 = TestCard("Right Enemy", 4, 1, "STRAIGHT")

    deploy_card(tm, p1, attacker, 0, 1)

    deploy_card(tm, p2, enemy1, 0, 0)
    deploy_card(tm, p2, enemy2, 0, 1)
    deploy_card(tm, p2, enemy3, 0, 2)

    print_board(p2)

    attack(tm, p1, attacker)

    print_board(p2)


# --------------------------------------------------
# TEST 4: RETICLE
# --------------------------------------------------

def test_reticle():

    print("\n========== RETICLE TEST ==========")

    tm, p1, p2 = create_match()

    attacker = TestCard("Reticle Attacker", 4, 3, "RETICLE")

    enemy1 = TestCard("Left Enemy", 5, 1, "STRAIGHT")
    enemy2 = TestCard("Right Enemy", 5, 1, "STRAIGHT")

    deploy_card(tm, p1, attacker, 0, 0)

    deploy_card(tm, p2, enemy1, 0, 0)
    deploy_card(tm, p2, enemy2, 1, 2)

    print_board(p2)

    print("Choose an enemy to attack:")
    print("Enemy 1: Row 0, Column 0")
    print("Enemy 2: Row 1, Column 2")

    try:
        row = int(input("Target row: "))
        column = int(input("Target column: "))
    except ValueError:
        print("Invalid coordinates!")
        return

    attack(tm, p1, attacker, (row, column))

    print_board(p2)


# --------------------------------------------------
# TEST 5: DEATH ABILITY
# --------------------------------------------------

def test_death_ability():

    print("\n========== DEATH ABILITY TEST ==========")

    tm, p1, p2 = create_match()

    attacker = TestCard("Executioner", 5, 1, "STRAIGHT")
    ozzie = Ozzie()

    deploy_card(tm, p1, attacker, 0, 1)
    deploy_card(tm, p2, ozzie, 0, 1)

    print(f"\n{p2.name}'s Ink BEFORE attack: {p2.ink}")

    print_board(p2)

    attack(tm, p1, attacker)

    print_board(p2)

    print(f"\n{p2.name}'s Ink AFTER attack: {p2.ink}")
    print(f"Ozzie in discard pile: {ozzie in p2.discard_pile}")
    print(f"Ozzie still on board: {ozzie in p2.played_cards}")


# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

def main():

    while True:

        print("\n================================")
        print("       TCG COMBAT TESTER")
        print("================================")

        print("1. Straight Attack")
        print("2. Diagonal Attack")
        print("3. Three-Way Attack")
        print("4. Reticle Attack")
        print("5. Death Ability (Ozzie)")
        print("0. Exit")

        choice = input("\nChoose a test: ")

        match choice:

            case "1":
                test_straight()

            case "2":
                test_diagonal()

            case "3":
                test_three_way()

            case "4":
                test_reticle()

            case "5":
                test_death_ability()

            case "0":
                print("Exiting combat tester!")
                break

            case _:
                print("Invalid selection!")


if __name__ == "__main__":
    main()