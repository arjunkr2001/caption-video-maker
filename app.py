import argparse
import os
import subprocess
import shutil

def main():

    FRAMES_DIR = "frames"

    VIDEO_DIR = "video-out"

    # Initialize the argument parser
    parser = argparse.ArgumentParser(description="Read input file and frame length")
    
    # Add -i for the input file and -fl for the number (as a float)
    parser.add_argument('-i', '--input', required=True, help="Path to the input file")
    parser.add_argument('-fps', '--frames_per_second', type=int, default=2, help="Number of frames per second default=2")
    parser.add_argument('-dt', '--dynamic_text', action='store_true', help="Enable dynamic sized word frames")
    parser.add_argument('-s', '--text_size', type=int, default=100, help="Size of text (default=100)")
    parser.add_argument('--keep_frames', action='store_true', help="Keep frames after processing")

    args = parser.parse_args()

    # Check if the file exists
    if os.path.isfile(args.input):
        try:
            with open(args.input, 'r') as file:
                # Read content and split by any whitespace (including spaces)
                words = file.read().split()

            os.makedirs(FRAMES_DIR, exist_ok=True)

            print("Creating video frames..")

            for index, word in enumerate(words):
                # Format the filename with leading zeros (e.g., frame_0000.jpg)
                frame_filename = f"frame_{index:04d}.jpg"
                frame_filepath = os.path.join(FRAMES_DIR, frame_filename)
                # GraphicsMagick command:
                # -size 1920x1080: Sets the 16:9 canvas size
                # -background black -fill white: Sets colors
                # -gravity center: Ensures the text is dead center
                # label: The text to render

                if args.dynamic_text:
                    gm_cmd = [
                        "gm", "convert", 
                        "-size", "1920x1080", 
                        "-background", "black", 
                        "-fill", "white", 
                        "-gravity", "center", 
                        f"label:{word}", 
                        frame_filepath
                    ]
                else:
                    gm_cmd = [
                        "gm", "convert", 
                        "-size", "1920x1080", 
                        "xc:black", 
                        "-fill", "white", 
                        "-gravity", "center",
                        "-pointsize", f"{args.text_size}", 
                        "-draw", f"text 0,0 '{word}'", 
                        frame_filepath
                    ]
            
                #print(f"Generating {output_filename} for word: '{word}'")
                # Run the command using subprocess (safer than os.system)
                subprocess.run(gm_cmd)
            
        except Exception as e:
            print(f"Error reading file: {e}")
    else:
        print(f"Error: File '{args.input}' not found.")

    os.makedirs(VIDEO_DIR, exist_ok=True)
    output_video_filename = "output.mp4"
    output_video_filepath = os.path.join(VIDEO_DIR, output_video_filename)

    ffmpeg_cmd = [
        "ffmpeg",
        "-y",                  # Overwrite output file if it exists
        "-framerate", str(args.frames_per_second),# Set how many frames per second
        "-i", "frames/frame_%04d.jpg", # Input pattern (matches your filenames)
        "-c:v", "libx264",     # Use H.264 video codec for compatibility
        "-pix_fmt", "yuv420p", # Ensure compatibility with most video players
        output_video_filepath
    ]

    print(f"Combining frames into {VIDEO_DIR}...")
    subprocess.run(ffmpeg_cmd, check=True)

    if not args.keep_frames:
        shutil.rmtree(FRAMES_DIR)

if __name__ == "__main__":
    main()
