import { useState } from 'react'
import './App.css'
import Card from './components/Card'
import CardDetails from './components/CardDetails'
import PlayerInfo from './components/PlayerInfo'


function App() {
  const cordelia = {
    name: "Cordelia Dudley",
    hp: 2,
    atk: 1,
    inkCost: 2,
    direction: "Straight",
    image: "/characters/Cordelia.jpg",
    description: "This card generates 2 ink at the start of your turn while it's in play.",
    groups: ["Mushy", "Sibling"]
  }

  const yvain = {
    name: "Yvain, Father of Lokeron",
    hp: 5,
    atk: 6,
    inkCost: 5,
    direction: "Three-Way",
    image: "/characters/Yvain.jpg",
    description: "When activated, this card makes every Lokeron card do a bonus attack.",
    groups: ["Lokeron", "Father of Lokeron"]
  }

  const [selectedCard, setSelectedCard] = useState(null)

  const [hand, setHand] = useState([cordelia, yvain])
  const [board, setBoard] = useState(Array(6).fill(null))
  const [offscreenLeft, setOffscreenLeft] = useState(null)
  const [offscreenRight, setOffscreenRight] = useState(null)
  const [draggedCardIndex, setDraggedCardIndex] = useState(null)

  const [player, setPlayer] = useState({
    name: "Player 1",
    ink: 3,
    actionsRemaining: 3
  })

  const [enemy, setEnemy] = useState({
    name: "Player 2",
    ink: 3,
    actionsRemaining: 3
  })

  function handleDragStart(index) {
    setDraggedCardIndex(index)
  }

  function handleDragOver(event) {
    event.preventDefault()
  }

  function handleDrop(event, slotIndex) {
    event.preventDefault()

    if (draggedCardIndex === null) return
    if (board[slotIndex] !== null) return

    const card = hand[draggedCardIndex]

    const newBoard = [...board]
    newBoard[slotIndex] = card

    setBoard(newBoard)
    setHand(hand.filter((_, index) => index !== draggedCardIndex))
    setDraggedCardIndex(null)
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

  return (
    <main className="game-container">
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
                </div>
              </div>

              <div className="battle-divider">- - - - -</div>

              <div className="player-area">
                <div className="board-layout">
                  <div className="board-slot offscreen" onDragOver={handleDragOver} onDrop={(event) => handleDropOffScreen(event, 0)}>
                    {offscreenLeft ? (
                    <Card key={offscreenLeft.name} {...offscreenLeft} />) : 
                    "Off-Screen"}
                  </div>

                  <div className="board">
                    {board.map((card, index) => (
                      <div
                        className="board-slot"
                        key={index}
                        onDragOver={handleDragOver}
                        onDrop={(event) => handleDrop(event, index)}
                      >
                        {card ? (
                        <Card key={card.name} {...card} onClick={() => setSelectedCard(card)} />) : 
                        "Empty"}
                      </div>
                    ))}
                  </div>
                
                <div className="board-slot offscreen" onDragOver={handleDragOver} onDrop={(event) => handleDropOffScreen(event, 1)}>
                  {offscreenRight ? (
                  <Card key={offscreenRight.name} {...offscreenRight} />) : 
                  "Off-Screen"}
                </div>

              </div>
              
            </div>

          </section>

        <div className="player-info-container">
          <PlayerInfo {...player} />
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
    </main>
  )
}

export default App