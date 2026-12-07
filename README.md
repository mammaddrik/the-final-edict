
## Development Setup

### Requirements

- Python 3.15+
- pip

### Installation

1. Clone the repository and navigate to the project directory.

2. Create a virtual environment:

   ```bash
   py -3.15 -m venv .venv
   ```

3. Activate the virtual environment:

   **Windows (CMD / Cmder):**

   ```cmd
   .venv\Scripts\activate.bat
   ```

   **Linux / macOS:**

   ```bash
   source .venv/bin/activate
   ```

4. Upgrade pip:

   ```bash
   python -m pip install --upgrade pip
   ```

5. Install the project and development dependencies:

   ```bash
   python -m pip install -e ".[dev]"
   ```
