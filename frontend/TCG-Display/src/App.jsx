import { useState, useEffect } from 'react'
import './App.css'
import Card from './components/Card'
import CardDetails from './components/CardDetails'
import PlayerInfo from './components/PlayerInfo'
import Deck from './components/Deck'
import Notification from './components/Notification'
import { io } from "socket.io-client"

function App() {
  const [screen, setScreen] = useState("lobby")
  const [gameIdInput, setGameIdInput] = useState("")
  const [myPlayerIndex, setMyPlayerIndex] = useState(null)
  const [createdGameId, setCreatedGameId] = useState(null)
  const [playerToken, setPlayerToken] = useState(null)

  const [game, setGame] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const [notification, setNotification] = useState(null)

  const [selectedCard, setSelectedCard] = useState(null)


  const [hand, setHand] = useState([])
  const [board, setBoard] = useState(Array(6).fill(null))

  const [player, setPlayer] = useState(null)
  const [enemy, setEnemy] = useState(null)

  const [offscreenLeft, setOffscreenLeft] = useState(null)
  const [offscreenRight, setOffscreenRight] = useState(null)

  const [draggedCardIndex, setDraggedCardIndex] = useState(null)

  const [contextMenu, setContextMenu] = useState(null)

  const [deck, setDeck] = useState([])

  const isMyTurn = game
    ? game.game_state.currentPlayer === 0
    : false;


  async function handleCreateGame() {
    try {
        const response = await fetch(
            "http://localhost:8080/api/games",
            { method: "POST" }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.error)
        }

        setGame(data)
        setCreatedGameId(data.game_id)
        setMyPlayerIndex(data.player_index)
        setPlayerToken(data.player_token)
        setScreen("waiting")

    } catch (error) {
        console.error(error)
        showNotification("Error", "Could not create game.")
    }
  }

  async function handleJoinGame() {
    try {
        const response = await fetch(
            `http://localhost:8080/api/games/${gameIdInput}/join`,
            { method: "POST" }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.error)
        }

        setGame(data)
        setMyPlayerIndex(data.player_index)
        setPlayerToken(data.player_token)
        setScreen("game")

    } catch (error) {
        console.error(error)
        showNotification("Join Failed", "Could not join that game.")
    }
  }

  function convertCard(card) {
    return {
      ...card,
      image: card.sprite
    }
  }

  function handleDragStart(index) {
    if (!isMyTurn) return
    setDraggedCardIndex(index)
  }

  function handleDragOver(event) {
    if (!isMyTurn) return
    event.preventDefault()
  }


  async function handleDrop(event, slotIndex) {
      event.preventDefault();

      if (!isMyTurn) return;
      if (draggedCardIndex === null) return;

      if (!game?.game_id || !playerToken) {
          showNotification("Action Failed!", "Missing game or player information.", "error");
          return;
      }

      const row = Math.floor(slotIndex / 3);
      const column = slotIndex % 3;

      const requestBody = {
          action: "PLAY",
          hand_index: draggedCardIndex,
          row: row,
          column: column,
          player_token: playerToken
      };

      try {
          const response = await fetch(
              `http://localhost:8080/api/games/${game.game_id}/actions`,
              {
                  method: "POST",
                  headers: {
                      "Content-Type": "application/json"
                  },
                  body: JSON.stringify(requestBody)
              }
          );

          const result = await response.json();

          if (!response.ok) {
              throw new Error(result.error || "Failed to play card.");
          }

          setGame(prevGame => ({
              ...prevGame,
              game_state: result.game_state
          }));

          setDraggedCardIndex(null);

          console.log("Card successfully played!");

      } catch (error) {
          console.error("Play error:", error);

          showNotification(
              "Action Failed!",
              error.message,
              "error"
          );
      }
  }

  function handleDropOffScreen(event, offscreenIndex) {
      event.preventDefault();

      if (!isMyTurn) return;
      if (draggedCardIndex === null) return;

      const card = hand[draggedCardIndex];

      if (!card) return;

      if (offscreenIndex === 0) {
        if (offscreenLeft !== null) return;
        setOffscreenLeft(card);
      }
      else if (offscreenIndex === 1) {
        if (offscreenRight !== null) return;
        setOffscreenRight(card);
      }
      else {
        return;
      }

      setHand(prevHand =>
        prevHand.filter((_, index) => index !== draggedCardIndex)
      );

      setDraggedCardIndex(null);
  }

  async function handleDiscard(card) {

      setContextMenu(null)

      if (!isMyTurn) return

      const body = {
          action: "DISCARD",
          card_id: card.id,
          player_token: playerToken
      }

      try {
          const response = await fetch(
              `http://localhost:8080/api/games/${game.game_id}/actions`,
              {
                  method: "POST",
                  headers: {
                      "Content-Type": "application/json"
                  },
                  body: JSON.stringify(body)
              }
          )

          const result = await response.json()

          if (!response.ok) {
              showNotification(
                  "Discard Failed!",
                  result.error,
                  "error"
              )
              return
          }

          setGame(prevGame => ({
              ...prevGame,
              game_state: result.game_state
          }))

          showNotification(
              "Discard Successful!",
              `${card.name} was discarded!`,
              "success"
          )

      } catch (error) {
          console.error(error)

          showNotification(
              "Connection Error!",
              "Could not communicate with the game server.",
              "error"
          )
      }
  }

  async function handleEndTurn() {
      if (!isMyTurn) return;

      if (!game?.game_id || !playerToken) {
          showNotification(
              "Action Failed!",
              "Missing game or player information.",
              "error"
          );
          return;
      }

      const requestBody = {
          action: "SKIP",
          player_token: playerToken
      };

      try {
          const response = await fetch(
              `http://localhost:8080/api/games/${game.game_id}/actions`,
              {
                  method: "POST",
                  headers: {
                      "Content-Type": "application/json"
                  },
                  body: JSON.stringify(requestBody)
              }
          );

          const result = await response.json();

          if (!response.ok) {
              throw new Error(result.error || "Could not end turn.");
          }

          setGame(prevGame => ({
              ...prevGame,
              game_state: result.game_state
          }));

          console.log("Turn ended successfully!");

      } catch (error) {
          console.error("End turn error:", error);

          showNotification(
              "Action Failed!",
              error.message,
              "error"
          );
      }
  }


  function handleContextMenu(event, card, location) {
    event.preventDefault()

    if (!isMyTurn) return

    setContextMenu({
      card: card,
      location: location,
      x: event.clientX,
      y: event.clientY
    })
  }

  useEffect(() => {
    async function createGame() {
        try {
            const response = await fetch(
                "http://127.0.0.1:8080/api/games",
                {
                    method: "POST"
                }
            )

            if (!response.ok) {
                throw new Error("Failed to create game!")
            }

            const data = await response.json()

            setGame(data)

        } catch (error) {
            setError(error.message)

        } finally {
            setLoading(false)
        }
    }

    createGame()

  }, [])

  useEffect(() => {
    if (!game) return

    const players = game.game_state.players

    // Load Player 1's hand.
    setHand(players[0].hand.map(convertCard))

    // Load Player 1's board.
    setBoard(
        players[0].board.flat().map(card =>
            card ? convertCard(card) : null
        )
    )

    // Load player information.
    setPlayer(players[0])
    setEnemy(players[1])

  }, [game])

  function showNotification(title, message, type = "error") {
    setNotification({ title, message, type })
  }

  async function handleAttack(attacker, target = null) {
    setContextMenu(null)

    if (!isMyTurn) return

    const body = {
      action: "ATTACK",
      attacker_id: attacker.id,
      player_token: playerToken
    }

    // Reticle attacks need target coordinates.
    if (target !== null) {
        body.target_row = target.row
        body.target_column = target.column
    }

    try {
        const response = await fetch(
            `http://localhost:8080/api/games/${game.game_id}/actions`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(body)
            }
        )

        const result = await response.json()

        if (!response.ok) {
            showNotification("Attack Failed!", result.error, "error")
            return
        }

        // Preserve game_id and replace the game state.
        setGame(prevGame => ({
            ...prevGame,
            game_state: result.game_state
        }))

        showNotification(
            "Attack Successful!",
            `${attacker.name} attacked!`,
            "success"
        )

    } catch (error) {
        console.error(error)

        showNotification(
            "Connection Error!",
            "Could not communicate with the game server.",
            "error"
        )
    }
  }

  async function handleResting(card) {

      setContextMenu(null)

      if (!isMyTurn) return

      const body = {
          action: "REST",
          card_id: card.id,
          player_token: playerToken
      }

      try {
          const response = await fetch(
              `http://localhost:8080/api/games/${game.game_id}/actions`,
              {
                  method: "POST",
                  headers: {
                      "Content-Type": "application/json"
                  },
                  body: JSON.stringify(body)
              }
          )

          const result = await response.json()

          if (!response.ok) {
              showNotification(
                  "Rest Failed!",
                  result.error,
                  "error"
              )
              return
          }

          setGame(prevGame => ({
              ...prevGame,
              game_state: result.game_state
          }))

          showNotification(
              "Rest Successful!",
              `${card.name} is now resting!`,
              "success"
          )

      } catch (error) {
          console.error(error)

          showNotification(
              "Connection Error!",
              "Could not communicate with the game server.",
              "error"
          )
      }
  }

  async function handleActivate(card) {
    setContextMenu(null)

    try {
        const response = await fetch(
            `${SERVER_URL}/api/games/${gameId}/actions`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    action: "ACTIVATE",
                    card_id: card.id,
                    player_token: playerToken
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            showNotification(data.error || "Activation failed");
            return;
        }

        setGame(data.game_state);
        showNotification(`${card.name} activated!`);

    } catch (error) {
        console.error("Activation error:", error);
        showNotification("Could not activate card.");
    }
  }

  useEffect(() => {
      if (!game?.game_id) return

      const socket = io("http://localhost:8080")

      socket.on("connect", () => {
          console.log("Connected!", socket.id)

          socket.emit("join_game", {
            game_id: game.game_id,
            player_token: playerToken
          })
      })

      socket.on("player_joined", () => {
          console.log("Player 2 joined!")
          setScreen("game")
      })

      socket.on("game_update", (updatedGameState) => {
        console.log("Received game update!");

        setGame(prevGame => ({
          ...prevGame,
          game_state: updatedGameState
        }));
      });

      return () => {
          socket.disconnect()
      }
  }, [game?.game_id, playerToken])



  // Test Pages for Parsing Errors
  if (loading) {
    return <h1>Creating game...</h1>
  }

  if (error) {
      return <h1>Error: {error}</h1>
  }

  // Page Content for join screen
  if (screen === "lobby") {
    return (
        <div className="lobby">
            <h1>FABLEFALL</h1>

            <section>
              <h2>Create a Game</h2>

              <button onClick={handleCreateGame}>
                  Create Game
              </button>

              {createdGameId && (
                  <div>
                      <p>Your Game ID:</p>
                      <strong>{createdGameId}</strong>

                      <button
                          onClick={() => navigator.clipboard.writeText(createdGameId)}
                      >
                          Copy Game ID
                      </button>
                  </div>
              )}
            </section>

            <section>
                <h2>Join a Game</h2>

                <input
                    value={gameIdInput}
                    onChange={(e) => setGameIdInput(e.target.value)}
                    placeholder="Enter Game ID"
                />

                <button onClick={handleJoinGame}>
                    Join Game
                </button>
            </section>
        </div>
    )
  }

  // Waiting for Player 2 Screen
  if (screen === "waiting") {
    return (
        <div className="lobby">
            <h1>Waiting for Player 2...</h1>

            <p>Share this code with your opponent:</p>

            <h2>{createdGameId}</h2>

            <button
                onClick={() => navigator.clipboard.writeText(createdGameId)}
            >
                Copy Game ID
            </button>

            <p>Waiting for someone to join!</p>
        </div>
    )
  }

  // Actual Page Content for Battles
  return (
    <main className="game-container" onClick={() => setContextMenu(null)}>
      <aside className="inspector">
        <CardDetails card={selectedCard} />
      </aside>
      
      <div className="game-content">
        <header className="game-header">
          <h1>TCG MATCH</h1>
          <div className="match-info">
              <div className={game.game_state.currentPlayer === 0
                              ? "your-turn"
                              : "enemy-turn"}>
                Turn {game?.game_state.turnNumber}

                {isMyTurn ? " — Your Turn" : " — Opponent's Turn"}
              </div>
          </div>
        </header>

          <div className="match-layout">
            <Notification notification={notification} setNotification={setNotification}/>

            <div className="enemy-info">
              <PlayerInfo {...enemy} isActive={!isMyTurn}/>
            </div>

            <section className="battlefield">

              <div className="player-area">
                <div className="board-layout">
                  <div className="board-slot offscreen enemy-hidden">
                    ???
                  </div>

                  <div className="board">
                    {enemy?.board?.slice().reverse().flat().map((card, i) => {
                      const displayCard = card ? convertCard(card) : null;

                      return (
                        <div className="board-slot" key={card?.id ?? i}>
                          {displayCard ? (
                            <Card
                              {...displayCard}
                              resting={displayCard.resting}
                              onClick={() => setSelectedCard(displayCard)}
                            />
                          ) : (
                            "Empty"
                          )}
                        </div>
                      );
                    })}
                  </div>
                  <div className="board-slot offscreen enemy-hidden">
                    ???
                  </div>
                </div>

              </div>

              <div className="battle-divider">- - - - -</div>

              <div className="player-area">
                <div className="board-layout">
                  

                  <div className="board-slot offscreen" onDragOver={handleDragOver} onDrop={(event) => handleDropOffScreen(event, 0)}>
                    {offscreenLeft ? <Card key={offscreenLeft.name} resting = {offscreenLeft.resting} onContextMenu={(event) => handleContextMenu(event, offscreenLeft, "board")} {...offscreenLeft}/> : "Off-Screen"}
                  </div>

                  <div className="board">
                    {board.map((card, index) => (
                      <div
                        className="board-slot"
                        key={index}
                        onDragOver={handleDragOver}
                        onDrop={(event) => handleDrop(event, index)}
                      >
                        {card ? 
                        (<Card key={card.name} {...card} resting = {card.resting} onContextMenu={(event) => handleContextMenu(event, card, "board")} onClick={() => setSelectedCard(card)} />) : 
                        "Empty"}
                      </div>
                    ))}
                  </div>
                
                <div className="board-slot offscreen" onDragOver={handleDragOver} onDrop={(event) => handleDropOffScreen(event, 1)}>
                  {offscreenRight ? <Card key={offscreenRight.name} resting = {offscreenRight.resting} onContextMenu={(event) => handleContextMenu(event, offscreenRight, "board")} {...offscreenRight} /> : "Off-Screen"}
                </div>


              

              </div>
              
            </div>

          </section>

          <div className="player-info-container">
            <PlayerInfo {...player} isActive={isMyTurn} />

            <button onClick={handleEndTurn}>
                End Turn
            </button>
          </div>
        
        </div>

        <footer className="player-hand">
          <div className="hand-cards">
            {hand.map((card, index) => (
              <Card
                key={index}
                {...card}
                onClick={() => setSelectedCard(card)}
                draggable={true}
                onDragStart={() => handleDragStart(index)}
              />
            ))}
          </div>
        </footer>
      </div>

      {contextMenu && (
        <div className="context-menu" style={{position: "fixed", left: contextMenu.x, top: contextMenu.y}} onClick={(event) => event.stopPropagation()}>
          <h3>{contextMenu.card.name}</h3>
          <button onClick={() => handleAttack(contextMenu.card)}>Attack</button>
          <button onClick={() => handleResting(contextMenu.card)}>Rest</button>
          <button onClick={() => handleActivate(contextMenu.card)}>Activate</button>
          <button onClick={() => handleDiscard(contextMenu.card)}>Discard</button>
        </div>
      )}
    </main>
  )
}

export default App