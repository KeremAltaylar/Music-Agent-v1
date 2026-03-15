import asyncio
from src.core.theory import Scale, Note
from src.core.generator import RhythmGenerator, MelodyGenerator
from src.io.midi_client import MidiClient
from src.io.osc_client import OscClient
import random

async def main():
    print("Initializing Music Agent...")
    
    # 1. Initialize Music Theory
    scale = Scale("C", "minor") # C Minor
    print(f"Scale: {scale.root_name} {scale.scale_type}")
    
    # 2. Initialize Generators
    melody_gen = MelodyGenerator(scale)
    rhythm = RhythmGenerator.euclidean_rhythm(16, 5) # 5 hits in 16 steps
    print(f"Rhythm Pattern: {rhythm}")
    
    # 3. Initialize IO
    midi = MidiClient()
    midi.open()
    osc = OscClient(ip="127.0.0.1", port=8000)
    
    print("Starting Loop (Press Ctrl+C to stop)...")
    try:
        step = 0
        melody_pos = 0
        # Generate a melody sequence
        melody_notes = melody_gen.random_walk(start_note_index=0, length=16)
        
        while True:
            # Check rhythm
            if rhythm[step % 16]:
                # Play note
                note = melody_notes[melody_pos % len(melody_notes)]
                print(f"Step {step}: PLAY {note}")
                
                # Send MIDI
                midi.send_note_on(channel=0, note=note.midi_value, velocity=100)
                
                # Send OSC modulation (random filter cutoff)
                cutoff = random.uniform(0.2, 0.8)
                osc.send_message("/filter/cutoff", cutoff)
                
                # Schedule Note Off
                await asyncio.sleep(0.1) # Note duration
                midi.send_note_off(channel=0, note=note.midi_value)
                
                melody_pos += 1
            else:
                # Rest
                print(f"Step {step}: ...")
                await asyncio.sleep(0.1)
                
            step += 1
            # 16th notes at 120 BPM = 125ms per step. Using 0.1s for simplicity.
            await asyncio.sleep(0.125 - 0.1 if rhythm[step % 16] else 0.125) 
            
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        midi.close()

if __name__ == "__main__":
    asyncio.run(main())
