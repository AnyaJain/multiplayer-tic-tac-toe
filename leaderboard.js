fetch("/api/leaderboard")
  .then(res => res.json())
  .then(data => {
    const tbody = document.querySelector("#leaderboard tbody");

    data.forEach((player, index) => {
      const row = document.createElement("tr");

      row.innerHTML = `
        <td>${index + 1}</td>
        <td>${player.name}</td>
        <td>${player.elo_rating}</td>
        <td>${player.is_online ? "🟢 Online" : "⚪ Offline"}</td>
      `;

      tbody.appendChild(row);
    });
  })
  .catch(err => console.error(err));