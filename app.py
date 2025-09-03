"""
    Преобразование mid файлов музыки в скрипт для Mikrotik
"""

from mido import MidiFile

def midi_to_freq(note):
    return int(440.0 * (2 ** ((note - 69) / 12.0)))

def ticks_to_length(ticks, tempo, ticks_per_beat):
    seconds = (ticks * tempo) / (ticks_per_beat * 1_000_000)
    return max(1, int(round(seconds * 10)))  # десятые доли секунды

midi = MidiFile("Название файла и путь.mid")
ticks_per_beat = midi.ticks_per_beat
tempo = 500000  # по умолчанию 120 BPM

output = []
time = 0
notes_on = {}

for msg in midi.tracks[0]:  # можно изменить трек
    time += msg.time
    if msg.type == 'set_tempo':
        tempo = msg.tempo
    elif msg.type == 'note_on' and msg.velocity > 0:
        notes_on[msg.note] = time
    elif msg.type in ('note_off', 'note_on') and msg.note in notes_on:
        start = notes_on.pop(msg.note)
        duration = time - start
        if duration > 10:
            freq = midi_to_freq(msg.note)
            length = ticks_to_length(duration, tempo, ticks_per_beat)
            output.append(f"/beep frequency={freq} length={length};")

# Сохранение в файл
with open("mikrotik_script.rsc", "w") as f:
    f.write('\n'.join(output))
