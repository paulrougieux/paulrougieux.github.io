#!/bin/bash
# Pomodoro script
# Appends to yearly CSV log file with headers if needed

BASE_DIR="$HOME/rp/bookmarkdown/work/pomodori"
YEAR=$(date +%Y)
LOG_FILE="$BASE_DIR/pomodori_log_$YEAR.csv"
# Daily goal drawn as a dashed line on the chart (see habits.md)
DAILY_TARGET=6

# Create base directory if it doesn't exist
mkdir -p "$BASE_DIR"

usage() {
    cat <<'HELP'
Usage: pomodoro.sh [25|50] description...
       pom description...        (alias for pomodoro.sh 25)
       pom -c | --chart          show the chart and log tail, log nothing
       pomc                      (alias for pomodoro.sh -c)
       pom -h | --help

  25 - for 25 minute pomodoro
  50 - for 50 minute pomodoro

Quotes around the description are optional: every word after the
duration is logged, so  pom this is my message  works.

Quote the description anyway if it contains characters the shell
interprets before the script sees them:
  '         apostrophe (don't): bash waits for a closing quote
  #         the rest of the line is dropped as a comment
  ; & | > ( split or redirect the command
  * ?       may expand to file names
Example: pom "don't forget #42 & review"
HELP
}

# Print an ascii bar chart of pomodori per day over the past N days (default 15),
# with a dashed line at DAILY_TARGET,
# followed by this week's and last week's totals (weeks start on Monday).
# A 50 minute session counts as 2 pomodori. Reads only the current year's log.
show_chart() {
    local log_file="$1" days="${2:-15}"
    # Weekends are left blank ("_") to split the chart visually into weeks
    local initials=(M T W T F _ _)
    local dates=() weekdays=() i
    for ((i = days - 1; i >= 0; i--)); do
        dates+=("$(date -d "$i days ago" +%Y-%m-%d)")
        weekdays+=("${initials[$(date -d "$i days ago" +%u) - 1]}")
    done
    local this_monday last_monday
    this_monday=$(date -d "$(($(date +%u) - 1)) days ago" +%Y-%m-%d)
    last_monday=$(date -d "$this_monday -7 days" +%Y-%m-%d)
    awk -F, -v dates="${dates[*]}" -v weekdays="${weekdays[*]}" \
        -v this_monday="$this_monday" -v last_monday="$last_monday" \
        -v target="$DAILY_TARGET" '
        NR > 1 {
            day = substr($1, 1, 10)
            count = ($2 == 50 ? 2 : 1)
            n[day] += count
            if (day >= this_monday) this_week += count
            else if (day >= last_monday) last_week += count
        }
        END {
            nd = split(dates, d, " ")
            split(weekdays, w, " ")
            max = 0
            for (i = 1; i <= nd; i++) {
                c[i] = n[d[i]] + 0
                if (c[i] > max) max = c[i]
            }
            # Always draw up to the target so the target line is visible
            if (max < target) max = target
            for (y = max; y >= 1; y--) {
                line = sprintf("%3d |", y)
                empty = (y == target ? " --" : "   ")
                for (i = 1; i <= nd; i++) line = line (c[i] >= y ? " ██" : empty)
                if (y == target) line = line " target"
                print line
            }
            line = "    +"
            for (i = 1; i <= nd; i++) line = line "---"
            print line
            line = "     "
            for (i = 1; i <= nd; i++) line = line sprintf("%3s", substr(d[i], 9, 2))
            print line
            line = "     "
            for (i = 1; i <= nd; i++) line = line sprintf("%3s", w[i] == "_" ? "" : w[i])
            print line
            printf "This week: %d pomodori, last week: %d pomodori\n\n",
                this_week, last_week
        }' "$log_file"
}

# Get duration from command line argument
DURATION=$1
shift
# Join all remaining arguments so quotes around the description are optional
DESCRIPTION="$*"

# Show help on request (pom -h works because the alias supplies the duration)
if [[ "$DURATION" == "-h" || "$DURATION" == "--help" \
      || "$1" == "-h" || "$1" == "--help" ]]; then
    usage
    exit 0
fi

# Show the chart and the log tail without logging anything
if [[ "$DURATION" == "-c" || "$DURATION" == "--chart" \
      || "$1" == "-c" || "$1" == "--chart" ]]; then
    if [[ -f "$LOG_FILE" ]]; then
        show_chart "$LOG_FILE"
        tail "$LOG_FILE"
    else
        echo "No log file yet: $LOG_FILE"
    fi
    exit 0
fi

# Validate duration
if [[ "$DURATION" != "25" && "$DURATION" != "50" ]]; then
    usage
    exit 1
fi

# Get current date and time
TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

# Check if file exists and add headers if not
if [[ ! -f "$LOG_FILE" ]]; then
    echo "timestamp,duration,description" > "$LOG_FILE"
fi

# Pomodori are logged when they end, so refuse an entry logged less than
# DURATION (25 or 50) minutes after the previous one: it cannot be a full pomodoro
LAST_LINE=$(tail -n 1 "$LOG_FILE")
if [[ "$LAST_LINE" =~ ^([0-9-]+\ [0-9:]+), ]]; then
    LAST_TIMESTAMP="${BASH_REMATCH[1]}"
    ELAPSED=$(( ($(date -d "$TIMESTAMP" +%s) - $(date -d "$LAST_TIMESTAMP" +%s)) / 60 ))
    if (( ELAPSED < DURATION )); then
        {
            printf '\a\e[1;41;97m%s\e[0m\n' \
                "  REFUSED: the previous pomodoro was logged less than $DURATION minutes ago!  "
            printf '\e[1;31m%s\e[0m\n' \
                "Last entry: $LAST_LINE" \
                "It was logged only $ELAPSED minutes ago." \
                "Wait $((DURATION - ELAPSED)) more minutes. Nothing was logged." \
                "Run pomc to show the chart and the log tail."
        } >&2
        exit 1
    fi
fi

# Append to yearly CSV log file
echo "$TIMESTAMP,$DURATION,\"$DESCRIPTION\"" >> "$LOG_FILE"

# Display the chart, then the last log lines as confirmation
show_chart "$LOG_FILE"
tail "$LOG_FILE"

