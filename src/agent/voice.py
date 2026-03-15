import random
import numpy as np
from src.core.theory import Scale, Note
from src.core.generator import StyleGenerator, RhythmGenerator
from dataclasses import dataclass
from typing import Optional, List, Dict, Tuple

@dataclass
class VoiceParams:
    midi_channel: int
    instrument_name: str
    mood: float = 0.5
    velocity: int = 100
    octave: int = 3
    active: bool = True
    is_drum: bool = False
    soloist_mode: bool = False
    identity: str = "straight"

class Voice:
    def __init__(self, name: str, midi_channel: int, is_drum: bool = False, identity: str = "straight"):
        self.name = name
        self.params = VoiceParams(
            midi_channel=midi_channel,
            instrument_name=name,
            is_drum=is_drum,
            identity=identity
        )
        self.style_gen = None
        self.sequence: List[Dict] = []
        self.current_chord_notes = []
        self.step_counter = 0

    def update_scale(self, scale: Scale):
        self.style_gen = StyleGenerator(scale)
        self.regenerate_sequence()
        
    def set_active_chord(self, chord_notes: List[Note]):
        self.current_chord_notes = chord_notes
        self.regenerate_sequence()

    def regenerate_sequence(self):
        if self.params.is_drum:
            # Drum logic remains separate or could be a style too
            # For now keep drum logic simple in get_next_events
            return
            
        if not self.style_gen or not self.current_chord_notes:
            return
            
        # Use StyleGenerator
        # Map params.mood to density/complexity if needed, but StyleGenerator handles it via identity mostly
        # We could pass mood to StyleGenerator later
        
        self.sequence = self.style_gen.generate_sequence(
            identity=self.params.identity,
            chord_notes=self.current_chord_notes,
            length=16,
            octave_shift=self.params.octave - 4
        )

    def get_next_events(self, global_step: int) -> List[Dict]:
        """
        Returns a list of events starting at this step.
        Each event: {'notes': [Note], 'duration': int, 'velocity': int}
        """
        if not self.params.active:
            return []
            
        idx = global_step % 16
        
        if self.params.is_drum:
            # Legacy Drum Logic
            # Drum Mapping: 36 (Kick), 38 (Snare), 42 (Closed Hat)
            if idx in [0, 8]:
                return [{'notes': [Note("Kick", 36)], 'duration': 1, 'velocity': 110}]
            elif idx in [4, 12]:
                return [{'notes': [Note("Snare", 38)], 'duration': 1, 'velocity': 110}]
            elif idx % 2 == 0: # Every 8th note
                 return [{'notes': [Note("Hat", 42)], 'duration': 1, 'velocity': 90}]
            return []
            
        # Check sequence
        events_now = []
        for event in self.sequence:
            if event['step'] == idx:
                events_now.append(event)
                
        return events_now
