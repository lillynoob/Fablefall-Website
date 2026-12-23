function Deck({ count, text="TCG", onClick }) {
  return (
    <div className="deck" onClick={onClick}>
      <div className="deck-image">
        <span>{text}</span>
      </div>
      <p>{count} Cards</p>
    </div>
  )
}

export default Deck