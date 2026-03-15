# Live Music Agent Architecture

## 1. System Overview
The system acts as an intelligent "Conductor" and "Composer" that collaborates with a human performer. It sits between the human's control signals (Drum Pads, GUI) and the sound engine (Ableton Live).

**Flow:**
`Human Input (GUI/Pad)` -> **`Music Agent (Python)`** -> `Ableton Live (MIDI/OSC)`

## 2. Architecture Layers

### Layer 1: The Composer (Music Intelligence)
This layer is responsible for the *content* of the music. It does not know about MIDI or OSC; it deals with abstract musical concepts.

*   **Music Theory Engine**:
    *   **Scale/Key Manager**: Defines available notes (e.g., C Minor, Dorian mode).
    *   **Harmonic Engine**: Generates chord progressions based on rules (Functional Harmony, Neo-Riemannian, or Stochastic).
    *   **Voice Leading**: logic to connect chords smoothly (e.g., minimizing voice movement).
*   **Part Generators**:
    *   **Rhythm Generator**: Euclidean algorithms, probability-based step sequencers.
    *   **Melody Generator**: Constrained random walks, pattern-based generation tailored to the current chord.
*   **Data Structure**:
    *   `Event`: `{ note, velocity, duration, timestamp }`
    *   `Part`: A collection of Events assigned to a Voice.

### Layer 2: The Bridge (I/O Protocol)
This layer translates abstract `Events` into specific protocols for Ableton Live.

*   **MIDI Interface**:
    *   Sends Note On/Off messages.
    *   **Channel Mapping**:
        *   Ch 1: Bass
        *   Ch 2: Pads/Harmony
        *   Ch 3: Lead/Arp
        *   Ch 10: Drums
*   **OSC Interface**:
    *   Used for high-resolution parameter control.
    *   **Address Schema**:
        *   `/instrument/{id}/filter`
        *   `/instrument/{id}/resonance`
        *   `/fx/reverb/size`
        *   `/global/tempo`

### Layer 3: The Conductor (Real-time Agent)
This is the "Brain" that stays awake and manages time and state.

*   **Scheduler / Clock**:
    *   A high-precision timer (using `asyncio` or a dedicated thread) that keeps the system in sync.
    *   Manages the "Playhead".
*   **Trigger Listener**:
    *   Listens for incoming MIDI (e.g., from a Drum Pad).
    *   Action: `On Trigger -> Generate New Section` or `Apply Variation`.
*   **Modulation Engine**:
    *   Runs LFOs (Low Frequency Oscillators) and Envelopes in code.
    *   Streams values via OSC to modulate Ableton parameters (e.g., slowly opening a filter on a synth).
*   **State Machine**:
    *   States: `Idle`, `Playing`, `Transitioning`.

## 3. Technology Stack

*   **Language**: Python 3.10+
*   **GUI**: 
    *   **Backend**: `FastAPI` (for serving the GUI and handling WebSocket connections).
    *   **Frontend**: `React` or `Vue.js` (running in a browser, accessible from tablets/phones).
    *   *Alternative*: `PyQt6` for a standalone desktop app (lower latency, easier setup, harder to use on tablet).
*   **Libraries**:
    *   `python-osc`: For Open Sound Control.
    *   `mido` + `python-rtmidi`: For MIDI I/O.
    *   `numpy`: For weighted random generation and rhythmic math.
    *   `asyncio`: For handling the real-time event loop.

## 4. Implementation Roadmap

1.  **Project Setup**: Initialize environment and structure.
2.  **Core Music Engine**: Build `Scale`, `Chord`, and `Generator` classes.
3.  **I/O Service**: Build `MidiSender` and `OscSender` classes.
4.  **Conductor Loop**: Implement the main scheduling loop.
5.  **GUI Prototype**: Create a simple control surface to trigger generation.
6.  **Ableton Integration**: Set up the Ableton project to receive the data.

## 5. Protocol Specification (Draft)

### OSC Addresses
| Address | Type | Range | Description |
| :--- | :--- | :--- | :--- |
| `/agent/start` | trigger | - | Start the conductor |
| `/agent/stop` | trigger | - | Stop the conductor |
| `/voice/1/param/1` | float | 0.0 - 1.0 | Generic parameter 1 for Voice 1 |
| `/global/complexity` | float | 0.0 - 1.0 | Affects generation density |

### MIDI Routing
| Channel | Role | Notes |
| :--- | :--- | :--- |
| 1 | **Kick/Bass** | Monophonic, low register |
| 2 | **Harmony** | Polyphonic, pads |
| 3 | **Lead** | Monophonic, high register |
| 4 | **FX/Texture** | Sporadic events |
