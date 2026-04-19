// Client-side WebSocket handler for lobby and game

let ws = null;
let currentUid = null;
let currentUserName = null;
let currentElo = null;
let currentRoomId = null;
let challengerUid = null;
let opponentUid = null;
let mySymbol = 'X'; // Will be set based on turn order

// Initialize on page load
document.addEventListener('DOMContentLoaded', init);

async function init() {
    // Get current user info from server
    await loadUserInfo();
    connectWebSocket();

    await fetchOnlinePlayers();
    
    setInterval(fetchOnlinePlayers, 10000);

    // Setup event listeners
    setupEventListeners();
    // Load leaderboard
    loadLeaderboard();
}

// [ADDED] Fetch current logged-in user's info from session
async function loadUserInfo() {
    try {
        const res = await fetch('/api/me');
        if (!res.ok) {
            window.location.href = '/';
            return;
        }
        const data = await res.json();
        currentUid = data.uid;
        currentUserName = data.name;
        currentElo = data.elo_rating;

        document.getElementById('user-name').textContent = currentUserName;
        document.getElementById('user-elo').textContent = currentElo;
    } catch (e) {
        console.error('Failed to load user info:', e);
        window.location.href = '/';
    }
}

// [TODO] // [ADDED] Establish WebSocket connection for real-time updates
function connectWebSocket() {
    // Use wss:// for HTTPS, ws:// for HTTP
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/${currentUid}`;

    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        console.log('WebSocket connected');
        setStatus('Connected to lobby', 'ok');
    };

    ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        handleWebSocketMessage(msg);
    };

    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setStatus('Connection error', 'error');
    };

    ws.onclose = () => {
        console.log('WebSocket disconnected');
        setStatus('Disconnected from lobby', 'error');
        // Attempt to reconnect after 3 seconds
        setTimeout(connectWebSocket, 3000);
    };
}

// [ADDED] Route incoming WebSocket messages to appropriate handlers
function handleWebSocketMessage(msg) {
    console.log('Received:', msg);

    switch (msg.type) {
        case 'lobby_update':
            updateLobby(msg.users);
            break;
        case 'challenge_received':
            showChallengeModal(msg.from_uid, msg.from_name);
            break;
        case 'challenge_declined':
            alert(`${msg.from_name || 'Player'} declined your challenge.`);
            break;
        case 'match_start':
            startMatch(msg);
            break;
        case 'board_update':
            updateBoard(msg.board, msg.turn);
            break;
        case 'game_over':
            endGame(msg);
            break;
        default:
            console.warn('Unknown message type:', msg.type);
    }
}

// [ADDED] Update lobby with current online players
function updateLobby(users) {
    const container = document.getElementById('lobby-container');
    if (!container) return;
    container.innerHTML = '';
    if (!users || users.length === 0) {
        container.innerHTML = '<p class="status muted">No other players online</p>';
        return;
    }

    container.innerHTML = '';
    users.forEach(user => {
        const card = document.createElement('div');
        card.className = 'person-card';
        if (user.uid === currentUid) {
            card.classList.add('self');
        }

        // <img src="https://via.placeholder.com/100" alt="${user.name}"> 
        // might be able to integrate image in card later
        card.innerHTML = `
        <h3>${user.name}</h3>
        <p class="elo">Rating: <strong>${user.elo_rating}</strong></p>
        <span class="badge online">Online</span>
    `;

        // Only allow challenging others, not yourself
        if (String(user.uid) !== String(currentUid)) {
            card.style.cursor = 'pointer'; // Visual cue that it's clickable
            card.addEventListener('click', () => sendChallenge(user.uid));
        }

        container.appendChild(card);
    });
}

// [ADDED] Send challenge to target player
function sendChallenge(targetUid) {
    if (!ws || ws.readyState !== WebSocket.OPEN) {
        alert('Not connected to server');
        return;
    }

    ws.send(JSON.stringify({
        action: 'challenge',
        target_uid: targetUid
    }));

    setStatus('Challenge sent...', 'info');
}

// [ADDED] Show modal when receiving a challenge
function showChallengeModal(fromUid, fromName) {
    challengerUid = fromUid;
    document.getElementById('challenger-name').textContent = fromName || 'Player';
    document.getElementById('challenge-modal').classList.add('active');
}

// [ADDED] Accept incoming challenge
function acceptChallenge() {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;

    ws.send(JSON.stringify({
        action: 'accept',
        challenger_uid: challengerUid
    }));

    document.getElementById('challenge-modal').classList.remove('active');
}

// [ADDED] Decline incoming challenge
function declineChallenge() {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;

    ws.send(JSON.stringify({
        action: 'decline',
        challenger_uid: challengerUid
    }));

    document.getElementById('challenge-modal').classList.remove('active');
    challengerUid = null;
}

// [ADDED] Initialize game when match starts
function startMatch(data) {
    currentRoomId = data.room_id;
    opponentUid = data.p1_uid === currentUid ? data.p2_uid : data.p1_uid;

    // Determine symbols: first player is X, second is O
    mySymbol = data.p1_uid === currentUid ? 'X' : 'O';
    const oppSymbol = mySymbol === 'X' ? 'O' : 'X';

    document.getElementById('your-symbol').textContent = mySymbol;
    document.getElementById('opponent-symbol').textContent = oppSymbol;
    document.getElementById('opponent-name-game').textContent = 'Opponent';

    // Clear board
    clearBoard();

    // Show game modal
    document.getElementById('game-modal').classList.add('active');

    // Update turn status
    updateTurnStatus(data.turn);
}

// [ADDED] Clear tic-tac-toe board
function clearBoard() {
    const cells = document.querySelectorAll('.cell');
    cells.forEach(cell => {
        cell.textContent = '';
        cell.className = 'cell';
    });
}

// [ADDED] Update board display after move
function updateBoard(board, turn) {
    const cells = document.querySelectorAll('.cell');

    board.forEach((value, index) => {
        if (value) {
            cells[index].textContent = value === currentUid ? mySymbol : (mySymbol === 'X' ? 'O' : 'X');
            cells[index].classList.add('filled');
            cells[index].classList.add(value === currentUid ? (mySymbol === 'X' ? 'x' : 'o') : (mySymbol === 'X' ? 'o' : 'x'));
        }
    });

    updateTurnStatus(turn);
}

// [ADDED] Update turn indicator
function updateTurnStatus(turn) {
    const statusEl = document.getElementById('game-status');
    if (turn === currentUid) {
        statusEl.textContent = 'Your turn!';
        statusEl.className = 'status ok';
    } else {
        statusEl.textContent = "Opponent's turn...";
        statusEl.className = 'status info';
    }
}

// [ADDED] Handle cell click for making moves
function handleCellClick(cellIndex) {
    if (!currentRoomId) return;

    ws.send(JSON.stringify({
        action: 'move',
        room_id: currentRoomId,
        cell: cellIndex
    }));
}

// [ADDED] Handle game end
function endGame(data) {
    const { winner, board } = data;

    // Update board one final time
    updateBoard(board, null);

    // Close game modal
    setTimeout(() => {
        document.getElementById('game-modal').classList.remove('active');

        // Show game over modal
        const titleEl = document.getElementById('gameover-title');
        const msgEl = document.getElementById('gameover-message');

        if (winner === 'Draw') {
            titleEl.textContent = '🤝 Draw!';
            msgEl.textContent = "It's a tie!";
            document.getElementById('elo-delta').textContent = '±0';
        } else if (winner === currentUid) {
            titleEl.textContent = '🏆 Victory!';
            msgEl.textContent = 'Congratulations!';
            document.getElementById('elo-delta').textContent = '+Rating';
            document.getElementById('elo-delta').classList.remove('negative');
        } else {
            titleEl.textContent = '😔 Defeat';
            msgEl.textContent = 'Better luck next time!';
            document.getElementById('elo-delta').textContent = '-Rating';
            document.getElementById('elo-delta').classList.add('negative');
        }

        document.getElementById('gameover-modal').classList.add('active');
    }, 500);

    currentRoomId = null;
}

// [ADDED] Forfeit current match
function forfeitMatch() {
    if (!currentRoomId) return;

    if (confirm('Are you sure you want to forfeit? You will lose ELO points.')) {
        ws.send(JSON.stringify({
            action: 'forfeit',
            room_id: currentRoomId
        }));

        document.getElementById('game-modal').classList.remove('active');
        currentRoomId = null;
    }
}

// [ADDED] Return to lobby after game
function returnToLobby() {
    document.getElementById('gameover-modal').classList.remove('active');
    // Reload user info to get updated ELO
    loadUserInfo();
    loadLeaderboard();
}

// [ADDED] Load global leaderboard
async function loadLeaderboard() {
    try {
        const res = await fetch('/api/leaderboard');
        const data = await res.json();

        const tbody = document.getElementById('leaderboard-body');
        tbody.innerHTML = '';

        data.forEach((user, index) => {
            const tr = document.createElement('tr');
            const rank = index + 1;
            const rankClass = rank <= 3 ? `rank-${rank}` : '';

            tr.innerHTML = `
                <td><span class="rank-badge ${rankClass}">${rank}</span></td>
                <td>${user.name}</td>
                <td><strong>${user.elo_rating}</strong></td>
                <td><span class="${user.is_online ? 'online-status' : 'offline-status'}"></span></td>
            `;

            tbody.appendChild(tr);
        });
    } catch (e) {
        console.error('Failed to load leaderboard:', e);
    }
}

// [ADDED] Logout handler
async function logout() {
    try {
        await fetch('/auth/logout', { method: 'POST' });
        window.location.href = '/';
    } catch (e) {
        console.error('Logout failed:', e);
        window.location.href = '/';
    }
}

// [ADDED] Set status message in lobby
function setStatus(msg, cls) {
    const container = document.getElementById('lobby-container');
    if (container.children.length === 1 && container.children[0].classList.contains('status')) {
        container.innerHTML = `<p class="status ${cls}">${msg}</p>`;
    }
}

async function fetchOnlinePlayers() {
    try {
        const response = await fetch('/api/online-players', {method: 'GET'});

        if (!response.ok) throw new Error('Network response was not ok1');

        const players = await response.json();
        updateLobby(players); // Hook into your existing render function
    } catch (error) {
        console.error('Error fetching online players:', error);
        const container = document.getElementById('lobby-container');
        container.innerHTML = '<p class="status error">Failed to load players.2</p>';
    }
}

// [ADDED] Setup all event listeners
function setupEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.tab;

            // Update tab buttons
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Update tab content
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            document.getElementById(`${target}-tab`).classList.add('active');

            // Load leaderboard when switching to it
            if (target === 'leaderboard') {
                loadLeaderboard();
            }
        });
    });

    // Challenge modal buttons
    document.getElementById('accept-challenge').addEventListener('click', acceptChallenge);
    document.getElementById('decline-challenge').addEventListener('click', declineChallenge);

    // Game board cells
    document.querySelectorAll('.cell').forEach((cell, index) => {
        cell.addEventListener('click', () => handleCellClick(index));
    });

    // Forfeit button
    document.getElementById('forfeit-btn').addEventListener('click', forfeitMatch);

    // Return to lobby button
    document.getElementById('return-lobby').addEventListener('click', returnToLobby);

    // Logout button
    document.getElementById('logout-btn').addEventListener('click', logout);
}