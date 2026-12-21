function PlayerInfo({ name, ink, actionsRemaining }) {
  return (
    <div className="player-info">
      <h2>{name}</h2>
      <p>Ink: {ink}</p>
      <p>Actions: {actionsRemaining}</p>
    </div>
  )
}

export default PlayerInfo