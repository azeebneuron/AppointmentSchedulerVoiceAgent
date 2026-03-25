const LIVEKIT_URL = "wss://your-project.livekit.cloud";
let room = null;
let connected = false;

async function toggleConnection() {
    if (connected) {
        await disconnect();
    } else {
        await connect();
    }
}

async function connect() {
    const btn = document.getElementById("connectBtn");
    const status = document.getElementById("status");

    btn.disabled = true;
    status.textContent = "Connecting...";
    status.className = "status connecting";

    try {
        // Request a token from your server (you'll need a token endpoint)
        const response = await fetch("/api/token");
        const { token } = await response.json();

        room = new LivekitClient.Room();

        room.on(LivekitClient.RoomEvent.TrackSubscribed, (track, publication, participant) => {
            if (track.kind === "audio") {
                const element = track.attach();
                document.body.appendChild(element);
            }
        });

        room.on(LivekitClient.RoomEvent.ActiveSpeakersChanged, (speakers) => {
            const indicator = document.getElementById("agentIndicator");
            const agentSpeaking = speakers.some(s => s.isAgent);
            indicator.classList.toggle("hidden", !agentSpeaking);
        });

        room.on(LivekitClient.RoomEvent.Disconnected, () => {
            updateUI(false);
        });

        await room.connect(LIVEKIT_URL, token);

        // Publish microphone
        await room.localParticipant.setMicrophoneEnabled(true);

        connected = true;
        updateUI(true);
    } catch (error) {
        console.error("Connection failed:", error);
        status.textContent = "Connection failed";
        status.className = "status disconnected";
        btn.disabled = false;
    }
}

async function disconnect() {
    if (room) {
        await room.disconnect();
        room = null;
    }
    connected = false;
    updateUI(false);
}

function updateUI(isConnected) {
    const btn = document.getElementById("connectBtn");
    const status = document.getElementById("status");

    btn.disabled = false;
    btn.textContent = isConnected ? "Disconnect" : "Connect";
    status.textContent = isConnected ? "Connected" : "Disconnected";
    status.className = isConnected ? "status connected" : "status disconnected";

    if (!isConnected) {
        document.getElementById("agentIndicator").classList.add("hidden");
    }
}
