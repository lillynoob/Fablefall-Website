function Card({ name, hp, atk, inkCost, image, onClick, draggable = false, onDragStart }) {
  return (
    <button className="card" onClick={onClick} draggable={draggable} onDragStart={onDragStart} type="button">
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