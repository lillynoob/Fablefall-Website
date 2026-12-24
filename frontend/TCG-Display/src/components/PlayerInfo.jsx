function PlayerInfo({ name, ink, actionsRemaining, isActive }) {
  return (
    <div className={`player-info ${isActive ? "active-player" : "inactive-player"}`}>
      <h2>{name}</h2>
      <p>Ink: {ink}</p>
      <p>Actions: {actionsRemaining}</p>
    </div>
  )
}

export default PlayerInfo