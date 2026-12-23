import { useState, useEffect } from 'react'
import './App.css'
import Card from './components/Card'
import CardDetails from './components/CardDetails'
import PlayerInfo from './components/PlayerInfo'
import Deck from './components/Deck'

function App() {

  const [game, setGame] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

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

  function convertCard(card) {
    return {
      ...card,
      image: card.sprite
    }
  }

  function handleDragStart(index) {
    setDraggedCardIndex(index)
  }

  function handleDragOver(event) {
    event.preventDefault()
  }

  async function handleDrop(event, slotIndex) {
    event.preventDefault()

    if (draggedCardIndex === null) return

    const row = Math.floor(slotIndex / 3)
    const column = slotIndex % 3

    try {
        const response = await fetch(
            `http://localhost:8080/api/games/${game.game_id}/actions`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    hand_index: draggedCardIndex,
                    row: row,
                    column: column
                })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.error || "Failed to play card")
        }

        // Replace our local game data with Python's updated state
        setGame(prevGame => ({
            ...prevGame,
            game_state: data.game_state
        }))

        setDraggedCardIndex(null)

    } catch (error) {
        console.error(error)
        alert(error.message)
    }
  }

  function handleDropOffScreen(event, offscreenIndex) {
    event.preventDefault()

    if (offscreenIndex === 0 && offscreenLeft !== null) return
    if (offscreenIndex === 1 && offscreenRight !== null) return
    if (draggedCardIndex === null) return

    const card = hand[draggedCardIndex]

    if(offscreenIndex == 0){
      setOffscreenLeft(card)
    } 
    if (offscreenIndex == 1){
      setOffscreenRight(card)
    }

    setHand(hand.filter((_, index) => index !== draggedCardIndex))
    setDraggedCardIndex(null)
  }

  async function handleEndTurn() {
    try {
        const response = await fetch(
            `http://localhost:8080/api/games/${game.game_id}/actions`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    action: "SKIP"
                })
            }
        )

        const data = await response.json()

        if (!response.ok) {
            throw new Error(data.error || "Failed to end turn")
        }

        setGame(prevGame => ({
            ...prevGame,
            game_state: data.game_state
        }))

    } catch (error) {
        console.error(error)
        alert(error.message)
    }
  }

  function handleContextMenu(event, card, location) {
    event.preventDefault()

    setContextMenu({
      card: card,
      location: location,
      x: event.clientX,
      y: event.clientY
    })
  }

  function drawCard() {
    if (deck.length === 0) return

    const card = deck[0]

    setHand(prevHand => [...prevHand, card])
    setDeck(prevDeck => prevDeck.slice(1))
  }

  useEffect(() => {
    async function createGame() {
        try {
            const response = await fetch(
                "http://localhost:8080/api/games",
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

  // Test Pages for Parsing Errors
  if (loading) {
    return <h1>Creating game...</h1>
  }

  if (error) {
      return <h1>Error: {error}</h1>
  }

  // Actual Page Content
  return (
    <main className="game-container" onClick={() => setContextMenu(null)}>
      <aside className="inspector">
        <CardDetails card={selectedCard} />
      </aside>
      
      <div className="game-content">
        <header className="game-header">
          <h1>TCG MATCH</h1>
          <div className="match-info">
            <span>Turn 1</span>
            <span>Player 1's Turn</span>
          </div>
        </header>

          <div className="match-layout">

            <div className="enemy-info">
              <PlayerInfo {...enemy} />
            </div>

            <section className="battlefield">

              <div className="player-area">

                <div className="board-layout">
                  <Deck count={0} text="🪦" />
                  <div className="board-slot offscreen enemy-hidden">
                    ???
                  </div>

                  <div className="board">
                    {Array.from({ length: 6 }, (_, i) => (
                      <div className="board-slot" key={i}>
                        Empty
                      </div>
                    ))}
                  </div>

                  <div className="board-slot offscreen enemy-hidden">
                    ???
                  </div>
                  
                  <Deck count={20} />
                </div>
              </div>

              <div className="battle-divider">- - - - -</div>

              <div className="player-area">
                <div className="board-layout">
                  
                  <Deck count={0} text="🪦" />

                  <div className="board-slot offscreen" onDragOver={handleDragOver} onDrop={(event) => handleDropOffScreen(event, 0)}>
                    {offscreenLeft ? <Card key={offscreenLeft.name} onContextMenu={(event) => handleContextMenu(event, offscreenLeft, "board")} {...offscreenLeft}/> : "Off-Screen"}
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
                        (<Card key={card.name} {...card} onContextMenu={(event) => handleContextMenu(event, card, "board")} onClick={() => setSelectedCard(card)} />) : 
                        "Empty"}
                      </div>
                    ))}
                  </div>
                
                <div className="board-slot offscreen" onDragOver={handleDragOver} onDrop={(event) => handleDropOffScreen(event, 1)}>
                  {offscreenRight ? <Card key={offscreenRight.name} onContextMenu={(event) => handleContextMenu(event, offscreenRight, "board")} {...offscreenRight} /> : "Off-Screen"}
                </div>

                <Deck count={20} />

              

              </div>
              
            </div>

          </section>

          <div className="player-info-container">
            <PlayerInfo {...player} />

            <button onClick={handleEndTurn}>
                End Turn
            </button>
          </div>
        
        </div>

        <footer className="player-hand">
          <div className="hand-cards">
            {hand.map((card, index) => (
              <Card
                key={card.name}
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
          <button onClick={() => setContextMenu(null)}>Attack</button>
          <button onClick={() => setContextMenu(null)}>Rest</button>
          <button onClick={() => setContextMenu(null)}>Activate</button>
          <button onClick={() => setContextMenu(null)}>Discard</button>
        </div>
      )}
    </main>
  )
}

export default App