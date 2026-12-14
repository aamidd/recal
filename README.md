# recal

Display a calendar and manage personal events and logs in the terminal.

> **Status:** Early development.

## Features

- **Terminal calendar:** View the current month, a specific month, or a full year with optional today highlighting (similar to Unix's `cal` command).
- **Event agenda:** Add, list, edit and remove scheduled events with optional times and notes.
- **Daily logs:** Record quick timestamped log entries via CLI arguments or `stdin`, and view them formatted.

## Installation

Requires Python 3.10+. Clone the repository and install it:

```bash
git clone https://github.com/aamidd/recal.git
cd recal
pip install .
```

## Usage

### Calendar
```bash
recal cal # Display current month
recal cal -m 3        # Display March of the current year
recal cal -y        # Display the full current year
recal cal -y 2027        # Display the full year 2027
```

### Events

```bash
# Add an event
recal add Eating lunch -d 2026-12-20 -t 14:30 -n Bring a spoon and a fork!

# List scheduled events
recal ls        # or: recal list

# Edit an event (by full ID or unique prefix)
recal edit r2d2 --title Eating dinner --time 15:14
recal edit r2d2 --clear-notes

# Remove event(s)
recal rm a1b2 r2d2
recal rm --all
```

### Logs

```bash
recal log Just played a game of chess, lost miserably.

# View recorded logs
recal logs
```

## License

MIT - see [LICENSE](LICENSE) for details.
