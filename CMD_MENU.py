import sys
import time
import msvcrt

# PRINT TIMES
TIME_PER_CHARACTER = 0.02
TIME_PER_SPACE = TIME_PER_CHARACTER * 2
TIME_PER_END_PUNCTUATION = TIME_PER_SPACE*2
TIME_PER_COMMA = TIME_PER_SPACE * 1.5
TIME_END_LINE = 0.2


def printWait(msg, waitTime=-1):

    WAIT_TIME = -1
    if ( waitTime != -1):
        WAIT_TIME = waitTime
    else:
        # If waittime not set, calculate it based on the length of msg


        # Get counts
        Counts_space = msg.count(' ')
        Counts_punct = msg.count('.') + msg.count('!') + msg.count('?') + msg.count('')
        Counts_comma = msg.count(',')
        Counts_normalchar = len(msg) - (Counts_space + Counts_punct + Counts_comma)
        # Finally, calculate wait time
        WAIT_TIME = TIME_PER_CHARACTER*Counts_normalchar + TIME_PER_SPACE*Counts_space + TIME_PER_END_PUNCTUATION*Counts_punct + TIME_PER_COMMA*Counts_comma
    #endelse

def printType(text):
    index = 0
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        delay = 0
        if char == ' ':
            delay = TIME_PER_SPACE
        elif char in ['.', '!', '?', ':']:
            delay = TIME_PER_END_PUNCTUATION
        elif char in [',', ';']:
            delay = TIME_PER_COMMA
        else:
            delay = TIME_PER_CHARACTER
        if index == len(text) - 1: # if last char
            delay += TIME_END_LINE
        time.sleep(delay)
        index += 1

    print()

def menu(options, default=-1):
    selected = default

    def display():
        # Move cursor to beginning of menu
        print(f"\033[{len(options)}A", end="")

        for i, option in enumerate(options):
            marker = ">" if i == selected else " "
            print(f"\033[2K{marker} {option}")

    # Initial display
    for i, option in enumerate(options):
        marker = ">" if i == selected else " "
        print(f"{marker} {option}")

    while True:
        key = msvcrt.getch()

        if key in (b'\xe0', b'\x00'):
            key = msvcrt.getch()

            if key == b'H':       # Up arrow
                selected = (selected - 1) % len(options)
            elif key == b'P':     # Down arrow
                selected = (selected + 1) % len(options)

        elif key == b'\r' or key == b'z':        # Enter
            if selected != -1:
                return (selected, options[selected])

        display()