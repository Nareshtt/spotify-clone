from pydub import AudioSegment

def time_to_ms(time_str):
    """
    Converts mm:ss or hh:mm:ss to milliseconds
    """
    parts = list(map(int, time_str.split(":")))
    if len(parts) == 2:
        minutes, seconds = parts
        return (minutes * 60 + seconds) * 1000
    elif len(parts) == 3:
        hours, minutes, seconds = parts
        return (hours * 3600 + minutes * 60 + seconds) * 1000
    else:
        raise ValueError("Invalid time format")

# ---- INPUT ----
input_file = input("Enter mp3 file path: ").strip()
start_time = input("Enter start time (mm:ss or hh:mm:ss): ").strip()
end_time = input("Enter end time (mm:ss or hh:mm:ss): ").strip()

# ---- LOAD AUDIO ----
audio = AudioSegment.from_mp3(input_file)

start_ms = time_to_ms(start_time)
end_ms = time_to_ms(end_time)

if start_ms >= end_ms or end_ms > len(audio):
    raise ValueError("Invalid time range")

# ---- REMOVE SECTION ----
edited_audio = audio[:start_ms] + audio[end_ms:]

# ---- SAVE ----
output_file = input_file.replace(".mp3", "_edited.mp3")
edited_audio.export(output_file, format="mp3")

print(f"✅ Edited file saved as: {output_file}")
