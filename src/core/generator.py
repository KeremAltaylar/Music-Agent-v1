import numpy as np
from typing import List, Tuple, Dict
import random
from .theory import Scale, Note, Chord

class RhythmGenerator:
    @staticmethod
    def euclidean_rhythm(steps: int, hits: int) -> List[int]:
        if hits >= steps: return [1] * steps
        rhythm = []
        bucket = 0
        for _ in range(steps):
            bucket += hits
            if bucket >= steps:
                bucket -= steps
                rhythm.append(1)
            else:
                rhythm.append(0)
        return rhythm

    @staticmethod
    def generate_complex_rhythm(length: int = 16, density: float = 0.5, style: str = "straight") -> List[Dict]:
        """
        Generates a list of rhythmic events.
        Returns: List of {'step': int, 'duration': int}
        """
        events = []
        current_step = 0
        
        # Duration weights based on style
        if style == "pads":
            durations = [16, 8]
            weights = [0.6, 0.4]
        elif style == "hypnotic":
            durations = [1, 2]
            weights = [0.8, 0.2]
        elif style == "soloist":
            durations = [1, 2, 3, 4, 6, 8]
            weights = [0.2, 0.3, 0.1, 0.2, 0.1, 0.1]
        elif style == "rhythm_guitar":
            durations = [2, 3, 4] # Strumming patterns often use 3 (dotted 8th)
            weights = [0.4, 0.3, 0.3]
        elif style == "gamelan":
            durations = [1] # Fast, uniform
            weights = [1.0]
        elif style == "minimalist":
            durations = [2, 4] # Steady
            weights = [0.7, 0.3]
        elif style == "afro_poly":
            durations = [2, 3, 4, 6] # Syncopated
            weights = [0.3, 0.3, 0.2, 0.2]
        else: # default/straight
            durations = [1, 2, 4]
            weights = [0.2, 0.4, 0.4]
            
        while current_step < length:
            # Decide if we play a note or rest
            if style != "pads" and style != "hypnotic" and random.random() > density:
                # Rest
                rest_len = random.choice([1, 2, 4])
                current_step += rest_len
                continue
                
            # Pick duration
            dur = np.random.choice(durations, p=weights)
            dur = int(dur)
            
            # Truncate if exceeds length
            if current_step + dur > length:
                dur = length - current_step
                
            events.append({'step': current_step, 'duration': dur})
            current_step += dur
            
        return events

class StyleGenerator:
    def __init__(self, scale: Scale):
        self.scale = scale
        
    def generate_sequence(self, identity: str, chord_notes: List[Note], length: int = 16, octave_shift: int = 0) -> List[Dict]:
        """
        Generates a full musical sequence (Notes + Rhythm) for a given identity over a chord.
        Returns: List of {'step': int, 'notes': List[Note], 'duration': int, 'velocity': int}
        """
        sequence = []
        if not chord_notes:
            return []

        # 1. Generate Rhythm
        rhythm_style = "straight"
        density = 0.5
        if identity == "pads":
            rhythm_style = "pads"
            density = 1.0
        elif identity == "hypnotic":
            rhythm_style = "hypnotic"
            density = 0.9
        elif identity == "rhythm_guitar":
            rhythm_style = "rhythm_guitar"
            density = 0.7
        elif identity == "soloist":
            rhythm_style = "soloist"
            density = 0.6
        elif identity == "extender":
            rhythm_style = "soloist"
            density = 0.3
        elif identity == "gamelan":
            rhythm_style = "gamelan"
            density = 0.9
        elif identity == "minimalist":
            rhythm_style = "minimalist"
            density = 0.8
        elif identity == "afro_poly":
            rhythm_style = "afro_poly"
            density = 0.7
            
        rhythm_events = RhythmGenerator.generate_complex_rhythm(length, density, rhythm_style)
        
        # 2. Assign Notes based on Identity
        melody_pos = 0
        
        for event in rhythm_events:
            step = event['step']
            dur = event['duration']
            vel = 100
            
            notes_to_play = []
            
            if identity == "pads":
                # Play full chord or Root+5th
                vel = 70
                for n in chord_notes:
                    notes_to_play.append(self._adjust_note(n, octave_shift))
                    
            elif identity == "rhythm_guitar":
                # Strum chords, maybe omit root if bass plays it
                vel = random.randint(80, 110)
                # Play 3 notes from chord
                for i in range(len(chord_notes)):
                    notes_to_play.append(self._adjust_note(chord_notes[i], octave_shift))

            elif identity == "hypnotic":
                # Arpeggio
                vel = random.randint(90, 100)
                note = chord_notes[melody_pos % len(chord_notes)]
                notes_to_play.append(self._adjust_note(note, octave_shift))
                melody_pos += 1
                
            elif identity == "bass_groove":
                vel = 110
                # Root on 1, others on offbeats
                target = 0 # Root
                if step % 4 != 0:
                    target = random.choice([0, 2]) # Root or 5th
                
                if target < len(chord_notes):
                    notes_to_play.append(self._adjust_note(chord_notes[target], octave_shift))

            elif identity == "extender":
                # Play high extensions (7th, 9th) if available, or just high chord tones
                vel = 60
                # Try to find upper structures
                candidates = chord_notes[2:] if len(chord_notes) > 2 else chord_notes
                note = random.choice(candidates)
                notes_to_play.append(self._adjust_note(note, octave_shift + 1)) # Shift up extra octave

            elif identity == "gamelan":
                # Interlocking: use step modulo to pick notes
                vel = 90
                # Use pentatonic subset if possible, but here just cycle chord tones rapidly
                note = chord_notes[step % len(chord_notes)]
                notes_to_play.append(self._adjust_note(note, octave_shift + 1))

            elif identity == "minimalist":
                # Steady arpeggio
                vel = 80
                note = chord_notes[step % len(chord_notes)]
                notes_to_play.append(self._adjust_note(note, octave_shift))

            elif identity == "afro_poly":
                # Accent on 3s
                vel = 100 if step % 3 == 0 else 70
                note = chord_notes[0]
                if step % 3 == 0:
                    note = chord_notes[0] # Root accent
                else:
                    note = random.choice(chord_notes[1:]) # Color on offbeats
                notes_to_play.append(self._adjust_note(note, octave_shift))

            elif identity == "soloist":
                # Random walk including passing tones? 
                # For now just chord tones with variation
                vel = random.randint(90, 120)
                note = random.choice(chord_notes)
                notes_to_play.append(self._adjust_note(note, octave_shift))

            else: # Default
                note = chord_notes[0]
                notes_to_play.append(self._adjust_note(note, octave_shift))

            if notes_to_play:
                sequence.append({
                    'step': step,
                    'notes': notes_to_play,
                    'duration': dur,
                    'velocity': vel
                })
                
        return sequence

    def _adjust_note(self, note: Note, octave_shift: int) -> Note:
        new_val = note.midi_value + (octave_shift * 12)
        new_val = max(0, min(127, new_val))
        return Note(note.name, new_val)

class MelodyGenerator:
    # Kept for backward compatibility if needed, but StyleGenerator replaces it
    def __init__(self, scale: Scale):
        self.scale = scale
    
    def random_walk(self, start_note_index: int, length: int, step_max: int = 2) -> List[Note]:
        return [] # Deprecated implementation

class HarmonyGenerator:
    def __init__(self, scale: Scale):
        self.scale = scale

    def generate_progression(self, length: int) -> List[int]:
        """
        Generates a chord progression (degrees, 1-based).
        """
        transitions = {
            1: [4, 5, 6, 2],
            2: [5, 1],
            3: [6, 4],
            4: [5, 1, 2],
            5: [1, 6, 4],
            6: [4, 2, 5],
            7: [1, 5]
        }
        
        progression = [1]
        current = 1
        
        for _ in range(length - 1):
            options = transitions.get(current, [1])
            current = int(np.random.choice(options))
            progression.append(current)
            
        return progression

    def get_chord_notes(self, degree: int, octave: int = 4, complexity: int = 0) -> List[Note]:
        """Returns the notes for a given scale degree based on complexity."""
        notes = self.scale.get_notes(start_octave=octave, num_octaves=3)
        root_idx = degree - 1
        
        # Triad
        indices = [root_idx, root_idx + 2, root_idx + 4]
        if complexity >= 1: indices.append(root_idx + 6) # 7th
        if complexity >= 2: indices.append(root_idx + 8) # 9th
        if complexity >= 3: indices.append(root_idx + 10) # 11th
        
        return [notes[idx] for idx in indices if idx < len(notes)]

    def get_chord_name(self, degree: int, complexity: int = 0) -> str:
        try:
            notes = self.scale.get_notes(start_octave=4, num_octaves=2)
            if degree - 1 + 4 >= len(notes):
                return f"Deg {degree}"
                
            root_note = notes[degree - 1].name
            
            root_val = notes[degree - 1].midi_value
            third_val = notes[degree + 1].midi_value
            is_major = (third_val - root_val) == 4
            
            qual = "" if is_major else "m"
            
            fifth_val = notes[degree + 3].midi_value
            if (fifth_val - root_val) == 6:
                qual = "dim"
                
            ext = ""
            if complexity == 1: ext = "7"
            elif complexity == 2: ext = "9"
            elif complexity >= 3: ext = "11"
            
            if qual == "dim" and complexity > 0:
                ext = "7b5" # Half-diminished
                
            roman = ["I", "II", "III", "IV", "V", "VI", "VII"][degree-1]
            return f"{roman} ({root_note}{qual}{ext})"
        except Exception:
            return f"Deg {degree}"
