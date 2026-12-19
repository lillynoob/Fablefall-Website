from game.player import Player
from game.turn_manager import TurnManager
from game.deck import create_test_deck
from game.player_actions import player_actions
from game.board_manager import BoardManager

def gameLoop():
    while(True):
        currentPlayer = turnManager.get_current_player()
        print(currentPlayer.name + "'s turn\n")
        print("Ink: " + str(currentPlayer.ink))
        print("Actions: " + str(currentPlayer.actions_remaining) + "\n")
        print("Your Hand:")

        for index, card in enumerate(currentPlayer.hand):
            print(str(index+1) + ". " + card.name + " - " + str(card.ink_cost))

        print("\nAVAILABLE ACTIONS // PLAY, ATTACK, DISCARD, SKIP, QUIT //")
        request = input("Pick Action: ")
        match request:
            case "PLAY":
                card = chooseCard()
                position = choosePosition()
                if position != None:
                    turnManager.perform_action(currentPlayer, player_actions[request], card, [int(position[0]),int(position[1])])
                else:
                    print("Board is full! Can't play card!")

            case "ATTACK":
                card = chooseBoardCard()
                if card != None:
                    turnManager.perform_action(currentPlayer, player_actions[request], card)
                else:
                    print("Board is empty! No cards to attack with!")
                

            case "SKIP":
                turnManager.end_turn()
        
            case "QUIT":
                break
        
        if(currentPlayer.actions_remaining <= 0):
            turnManager.end_turn()

def chooseCard():
    while(True):
        currentPlayer = turnManager.get_current_player()

        print("Your Hand:")
        for index, card in enumerate(currentPlayer.hand):
            print(str(index+1) + ". " + card.name + " - " + str(card.ink_cost))

        choice = input("\nWhich Card Will You Pick: ")

        if 0 <= (int(choice)-1) < len(currentPlayer.hand):
            return currentPlayer.hand[int(choice)-1]
        else:
            print("\nNon-Playable Card, Please Try Again.\n")

def choosePosition():
    currentPlayer = turnManager.get_current_player()
    if not currentPlayer.board_is_full():
        while(True):
            print("Your Board:")
            print(currentPlayer.board)

            choice = input("\nWhich Position Will You Pick? (Format a 'x,y'): ")
            if 0 <= int(choice.split(",")[1]) < len(currentPlayer.board[0]) and 0 <= int(choice.split(",")[0]) < len(currentPlayer.board):
                return choice.split(",")
            else:
                print("\nCan't place card there, please select another tile.\n")
    return None

def chooseBoardCard():
    currentPlayer = turnManager.get_current_player()
    if not currentPlayer.board_is_empty():
        while(True):
            print("Your Board:")
            print(currentPlayer.board)

            choice = input("\nWhich Card Will You Pick? (Format a 'x,y'): ")
            if 0 <= int(choice.split(",")[1]) < len(currentPlayer.board[0]) and 0 <= int(choice.split(",")[0]) < len(currentPlayer.board):
                return choice.split(",")
            else:
                print("\nCan't place card there, please select another tile.\n")
    return None



print("\n=========================\nTCG MATCH\n=========================")

player1 = Player("Player 1", create_test_deck())
player2 = Player("Player 2", create_test_deck())
turnManager = TurnManager([player1,player2],3,1)

turnManager.start_turn(turnManager.get_current_player())

gameLoop()

print("\nCurrent hand:")
