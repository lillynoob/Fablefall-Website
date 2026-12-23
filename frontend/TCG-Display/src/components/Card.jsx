function Card({ name, hp, atk, inkCost, image, onClick, onContextMenu, resting = false, draggable = false, onDragStart }) {
  return (
    <button className={`card ${resting ? "resting" : ""}`} onClick={onClick} onContextMenu={onContextMenu} draggable={draggable} onDragStart={onDragStart} resting={resting} type="button">
      <h3>{name}</h3>

      <div className="card-info">
        <span>❤️{hp}</span>
        <span>🗡️{atk}</span>
        <span>✒️{inkCost}</span>
      </div>

      <div className="card-art">
        <img src={image} alt={name} />
      </div>
    </button>
  )
}

export default Card