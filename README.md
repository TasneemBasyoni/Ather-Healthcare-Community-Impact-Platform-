# ATHER — Healthcare & Community Impact Platform

ATHER is a Python-based project designed to support blood donation and medical-supply donation by connecting donors, hospitals, and administrators through a role-based system.

The repository contains the **Python source-code application** and a separate **GUI demonstration**. The GUI is provided to illustrate how the platform could look and how users could navigate its main workspaces. It uses separate demonstration accounts and data; it is **not connected to the JSON data used by the Python application**.

## Project Components

### 1. Python Application (Source Code)

The main application is implemented in Python and uses JSON files for local data storage. It can be explored, modified, and run from the source code.

Current application roles:

- **Donor** — can view blood requests, make blood and medical donations, review donation history, collect points, and redeem rewards.
- **Hospital** — can manage blood requests and review or verify donations associated with the hospital.
- **Admin** — can view users, requests, and donations; manage rewards; verify donations; and view reports and statistics.

Main features include:

- Login and registration
- Blood-request management, including emergency requests
- Blood-donation records
- Medical-supply donation records
- Donation verification
- Points and rewards
- Reward redemption and redemption history
- Reports and statistics
- JSON-based local data storage

### 2. GUI Demonstration

A separate graphical interface is available as a demonstration of the intended user experience. The screenshots show a login screen and role-based workspaces for Donors and Hospitals, with an Admin workspace also represented in the interface.

The GUI is intended to demonstrate the visual concept and navigation of ATHER. **It is separate from the Python application's JSON data and accounts.** The accounts, sample figures, and records displayed in the GUI may differ from the data stored in the source-code application. Actions or changes in one should not be expected to appear in the other.

The GUI demonstration is currently provided separately from the Python source-code workflow. See the repository files for the available Windows executable, if included.

## Project Structure

```text
ATHER/
├── data/               # JSON data files used by the Python application
├── menus/              # Main menu and role-specific menus
├── models/             # Classes representing users and platform entities
├── services/           # Application logic and operations
├── testing/            # Project test files
├── utils/              # Validation, file handling, and ID utilities
├── main.py             # Entry point for the Python application
├── README.md           # Project documentation
├── .gitignore          # Files and folders excluded from Git
└── ATHER.exe           # Windows GUI/demo executable, if included
```

## Code Organization

The source code is separated by responsibility:

- **`main.py`** starts the application by calling the main menu.
- **`menus/`** contains the console menus and routes users to the features available for their roles.
- **`models/`** contains the classes used to represent entities such as donors, hospitals, administrators, donations, blood requests, rewards, campaigns, and redemptions.
- **`services/`** contains the operations behind authentication, blood requests, donations, verification, points, rewards, and reporting.
- **`data/`** contains the JSON files used for local persistence.
- **`utils/`** contains shared helper functions for validation, file management, and ID generation.
- **`testing/`** contains test modules for selected project features.

## Technologies

- Python
- Object-Oriented Programming (OOP)
- JSON for local data storage
- Python standard library
- Windows executable for the separate GUI demonstration, if included

## Run the Python Application from Source

### Requirements

- Python 3 installed
- A terminal or an IDE such as Visual Studio Code

The source application uses Python modules included in the project and JSON files stored in the `data/` directory.

### Steps

1. Download or clone this repository.
2. Extract the project folder, if downloaded as a ZIP file.
3. Open the project root folder in a terminal or in Visual Studio Code.
4. Run:

```bash
python main.py
```

On some Windows installations, use:

```bash
py main.py
```

The main menu will appear in the terminal. Follow the prompts to register or log in and access the relevant role menu.

**Important:** Run `main.py` from the project root directory so the package imports and relative data-file paths resolve as expected.

## GUI Demonstration on Windows

If `ATHER.exe` is included in the repository, it can be opened on a compatible Windows computer to view the graphical demonstration.

The executable is provided to preview the interface. It is separate from the Python source application's JSON-backed data and accounts. The GUI demonstration should not be treated as a live interface to the source application's stored records.

For code review and development, use the Python source files and the instructions in **Run the Python Application from Source**.

## Data and Privacy Notice

The `data/` directory contains JSON files used by the source application. Before making the repository public, review these files and ensure they contain only fictional or otherwise safe sample data.

Do not publish real personal information, phone numbers, national ID numbers, passwords, or private account details. Use fictional test records for a public demonstration.

## Testing

The `testing/` directory contains test modules for selected project functionality. Run tests from the project root with:

```bash
python -m unittest discover -s testing
```

Test coverage may not include every feature of the application.

## Project Purpose

ATHER explores how a digital platform could support blood and medical-supply donations, help hospitals manage requests, and encourage community participation through donation records and a points-and-rewards concept.
