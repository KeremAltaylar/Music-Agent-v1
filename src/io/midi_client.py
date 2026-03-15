import mido
import time
import asyncio
from typing import Optional

class MidiClient:
    def __init__(self, port_name: Optional[str] = None):
        self.port_name = port_name
        self.output = None
        self.loop = asyncio.get_event_loop()
        
    def open(self):
        try:
            # Create a virtual MIDI port that Ableton can see
            print("Creating Virtual MIDI Port: 'MusicAgent'")
            self.output = mido.open_output('MusicAgent', virtual=True)
        except Exception as e:
            print(f"Error creating virtual MIDI port: {e}")
            print("Falling back to dummy mode.")
            self.output = None

    def send_note_on(self, channel: int, note: int, velocity: int = 100):
        if self.output:
            msg = mido.Message('note_on', channel=channel, note=note, velocity=velocity)
            self.output.send(msg)
        else:
            print(f"[MIDI] CH:{channel} ON {note} vel={velocity}")

    def send_note_off(self, channel: int, note: int):
        if self.output:
            msg = mido.Message('note_off', channel=channel, note=note)
            self.output.send(msg)
        else:
            print(f"[MIDI] CH:{channel} OFF {note}")

    def close(self):
        if self.output:
            self.output.close()
