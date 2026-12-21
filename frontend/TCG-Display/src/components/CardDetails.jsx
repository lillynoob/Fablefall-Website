
function CardDetails({ card }) {
  if (!card) {
    return (
      <aside className="card-details empty-details">
        <h2>Card Inspector</h2>
        <p>Select a card to view its details.</p>
      </aside>
    )
  }

  return (
    <aside className="card-details">
      <h2>{card.name}</h2>

      <div className="details-art">
        <img src={card.image} alt={card.name} />
      </div>

      <div className="details-stats">
        <span>❤️{card.hp}</span>
        <span>🗡️{card.atk}</span>
        <span>✒️{card.inkCost}</span>
      </div>

      <h3>Attack Direction</h3>
      <p>{card.direction}</p>

      <h3>Ability</h3>
      <p>{card.description}</p>

      <h3>Groups</h3>
      <div className="details-groups">
        {card.groups.map((group) => (
          <span key={group}>{group}</span>
        ))}
      </div>
    </aside>
  )
}

export default CardDetails
