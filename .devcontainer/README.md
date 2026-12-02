# Purple Phantom IDE (devcontainer)

This folder makes a GitHub Codespace set itself up for Purple Phantom:

- Python 3.12 with the VS Code Python extensions
- CPU PyTorch installed automatically (`setup.sh`, run once at creation)
- A seed check that prints the lesson count (expect 3224 lines)

To use it: create the codespace from the `purple-phantom-from-scratch`
branch. Setup runs on its own; watch for `== READY ==` in the terminal.

If a codespace was created before this file existed, run it by hand from
the repo root: `bash .devcontainer/setup.sh`
