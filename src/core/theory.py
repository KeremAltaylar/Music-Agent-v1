from dataclasses import dataclass
from typing import List, Optional

@dataclass(frozen=True)
class Note:
    name: str
    midi_value: int
    
    def __repr__(self):
        return f"{self.name}({self.midi_value})"

class Scale:
    # Intervals in semitones
    INTERVALS = {
        "major": [0, 2, 4, 5, 7, 9, 11],
        "minor": [0, 2, 3, 5, 7, 8, 10],
        "dorian": [0, 2, 3, 5, 7, 9, 10],
        "phrygian": [0, 1, 3, 5, 7, 8, 10],
        "lydian": [0, 2, 4, 6, 7, 9, 11],
        "mixolydian": [0, 2, 4, 5, 7, 9, 10],
        "locrian": [0, 1, 3, 5, 6, 8, 10],
        "chromatic": list(range(12)),
        "hirajoshi": [0, 2, 3, 7, 8],
        "iwato": [0, 1, 5, 6, 10],
        "pelog": [0, 1, 3, 7, 8],
        "whole_tone": [0, 2, 4, 6, 8, 10],
        "prometheus": [0, 2, 4, 6, 9, 10],
        "gypsy_minor": [0, 2, 3, 6, 7, 8, 11]
    }
    
    NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

    def __init__(self, root: str, scale_type: str = "minor"):
        self.root_name = root
        self.scale_type = scale_type.lower()
        self.root_val = self._name_to_val(root)
        
        if self.scale_type not in self.INTERVALS:
            raise ValueError(f"Unknown scale type: {scale_type}")
            
    def _name_to_val(self, name: str) -> int:
        """Converts note name (e.g. 'C', 'F#') to 0-11 value."""
        # Simple parsing, assumes standard naming
        base = name.upper()
        try:
            return self.NOTE_NAMES.index(base)
        except ValueError:
            # Handle flats if necessary, simplistic for now
            if base.endswith("B") and len(base) == 2:
                # convert flat to sharp (e.g. Db -> C#)
                natural = base[0]
                idx = self.NOTE_NAMES.index(natural)
                return (idx - 1) % 12
            raise ValueError(f"Invalid note name: {name}")

    def get_notes(self, start_octave: int = 0, num_octaves: int = 1) -> List[Note]:
        """Returns a list of Note objects for the scale across octaves."""
        intervals = self.INTERVALS[self.scale_type]
        notes = []
        
        base_midi = (start_octave + 1) * 12 + self.root_val
        
        for oct_idx in range(num_octaves):
            current_base = base_midi + (oct_idx * 12)
            for interval in intervals:
                midi_val = current_base + interval
                if midi_val > 127:
                    continue
                # Determine name
                chromatic_idx = midi_val % 12
                note_name = self.NOTE_NAMES[chromatic_idx]
                notes.append(Note(note_name, midi_val))
                
        return notes

    def get_degree(self, degree: int) -> int:
        """Returns the interval (semitones) for a given scale degree (1-based)."""
        intervals = self.INTERVALS[self.scale_type]
        # logic for degrees > 7 (extensions)
        octave_shift = (degree - 1) // 7
        base_degree = (degree - 1) % 7
        return intervals[base_degree] + (octave_shift * 12)

@dataclass
class Chord:
    root: Note
    quality: str # "maj", "min", "dim", "aug"
    notes: List[Note]
    
    def __repr__(self):
        return f"Chord({self.root.name} {self.quality}, {self.notes})"
