<div align="center">

# COVID-19 Data Analysis Application

**An interactive web application for exploring, managing and analysing global COVID-19 data.**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-red.svg)](https://streamlit.io/)
[🚀 Live Application](https://cst1510-covid-dashboard.streamlit.app)
<img src="screenshots/dashboard.png" alt="COVID-19 Dashboard" width="800">

</div>

---

## About

This application was developed as part of the CST1510 Software Development Project at Middlesex University.

It allows users to explore global COVID-19 statistics, compare countries and continents, manage database records and visualise data through interactive charts and a world map.

The application also includes an AI assistant powered by Groq, allowing users to ask questions about the dataset in natural language.

The COVID-19 data is obtained from the [disease.sh API](https://disease.sh/v3/covid-19/countries).

## Features

### User Authentication
- User registration and login.
- Secure password hashing using bcrypt.
- Password strength validation.
- Password recovery using a recovery code.

### Data Exploration
- View COVID-19 records stored in the SQLite database.
- Search, filter and sort records.
- Explore statistics from different countries and continents.

### Interactive Dashboard
- Display key COVID-19 statistics.
- Interactive world map showing global COVID-19 data.
- Bar charts and line charts for data visualisation.
- Compare COVID-19 statistics using dashboard filters.

### Data Management
- Add new records to the database.
- Edit existing records.
- Delete records with confirmation.

### AI Assistant
- Ask questions about the COVID-19 dataset.
- Generate answers using the Groq API.
- Maintain conversation history.
- Clear the conversation when needed.
- Instruct the AI to reject unrelated questions.

### Additional Features
- Object-oriented programming using the DataAssistant class.
- Automatic database setup for deployment.
- Automated testing using pytest.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| SQLite | Database storage and management |
| Pandas | Data processing and analysis |
| Plotly | Interactive world map and visualisation |
| bcrypt | Password hashing and security |
| Groq API | AI-powered data assistant |
| OpenAI SDK | Communication with the AI provider |
| pytest | Automated testing |
| Git and GitHub | Version control and project storage |
| Visual Studio Code | Code development |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

### Installation

Clone the repository and install the required dependencies.

```bash
git clone https://github.com/bhaveshduss06/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

For Windows users, activate the virtual environment using:

```bash
.venv\Scripts\activate
```

The application can be accessed through http://localhost:8501 or the local URL displayed in the terminal.

### Configuration

The AI assistant requires a Groq API key.

1. Create an account at https://console.groq.com/.
2. Generate an API key.
3. Create a `.streamlit/secrets.toml` file.
4. Add the API key as shown below.

```toml
AI_API_KEY = "your-api-key-here"
```

Restart the application after adding the API key.

**Important:** Never share your actual API key or commit the secrets.toml file to GitHub.

The other application features can be used without an AI API key.

## Usage

1. **Register and Login** – Create an account using a strong password and log in to access the application.

2. **Data Page** – View, search and filter COVID-19 records stored in the database.

3. **Dashboard** – Explore statistics, interactive charts and a world map to compare countries and continents.

4. **Manage Page** – Add, edit and delete records in the database.

5. **Ask AI** – Ask questions about the COVID-19 dataset using the Groq-powered AI assistant.

6. **Password Recovery** – Reset your password using your recovery code if you forget it.

7. **Logout** – Sign out of the application securely.

## Project Structure

```text
CST1510_CW2/
├── app_model/
│   ├── __init__.py
│   ├── ai.py
│   ├── db.py
│   ├── records.py
│   ├── schema.py
│   ├── session.py
│   └── users.py
├── DATA/
│   └── raw.csv
├── pages/
│   ├── 1_Data.py
│   ├── 2_Dashboard.py
│   ├── 3_Manage.py
│   └── 4_Ask_AI.py
├── tests/
│   └── test_project.py
├── .gitignore
├── fetch_data.py
├── load_data.py
├── main.py
├── README.md
└── requirements.txt
```

- `app_model/` – Contains the database, authentication, session management and AI functions.
- `DATA/` – Stores the COVID-19 dataset.
- `pages/` – Contains the different Streamlit application pages.
- `tests/` – Contains automated tests for the application.
- `fetch_data.py` – Retrieves data from the API.
- `load_data.py` – Loads the dataset into the SQLite database.
- `main.py` – Main entry point of the application.
- `requirements.txt` – Lists the required Python libraries.
- `.gitignore` – Prevents private and unnecessary files from being uploaded to GitHub.

## Testing

Automated tests were written using pytest to check that the main features of the application work correctly.

The tests cover areas such as:

- User registration and login
- Password validation and security
- Database operations
- Adding, updating and deleting records
- AI assistant functionality

To run the tests, use the following command:

```bash
python -m pytest
```

### Test Results

All 16 automated tests passed successfully.

Manual testing was also carried out through the Streamlit interface to check the dashboard, authentication, record management and AI assistant.

## Application Screenshots

### Login Page
![Login Page](screenshots/login.png)

### Data Page
![Data Page](screenshots/data.png)

### Interactive Dashboard
![Dashboard](screenshots/dashboard.png)

### Record Management
![Manage Page](screenshots/manage.png)

### AI Assistant
![Ask AI](screenshots/ask_ai.png)

## Security

The application includes several security measures to protect user information and database records.

- Passwords are hashed and salted using bcrypt instead of being stored as plain text.
- Password strength validation requires at least eight characters, including uppercase and lowercase letters, a number and a special character.
- Parameterised SQL queries are used to help prevent SQL injection.
- Session management prevents unauthenticated users from accessing protected pages.
- Password recovery is available through a recovery code.
- API keys are stored securely using Streamlit secrets or environment variables.
- The local SQLite database and secret configuration files are excluded from GitHub using `.gitignore`.

## Deployment

The application is deployed using Streamlit Community Cloud.

[Access the live application](https://cst1510-covid-dashboard.streamlit.app)

The SQLite database is automatically initialised when the application starts.

The Groq API key is securely stored using Streamlit Secrets.

Access to the deployed application is restricted to authorised viewers.

## Author

**Dussaye Bhavesh Kumar**

- Student ID: M01151020
- Programme: BSc (Hons) Artificial Intelligence and Data Science
- University: Middlesex University Mauritius
- Module: CST1510
- GitHub: [bhaveshduss06](https://github.com/bhaveshduss06)

## Acknowledgements

### Data Source

The COVID-19 dataset was obtained from the disease.sh API.

- [disease.sh COVID-19 API](https://disease.sh/v3/covid-19/countries)

The data includes countries, continents, confirmed cases, deaths, recoveries, active cases and population figures.

### Libraries and Technologies

- [Streamlit](https://docs.streamlit.io/)
- [Pandas](https://pandas.pydata.org/)
- [Requests](https://docs.python-requests.org/)
- [Plotly](https://plotly.com/python/)
- [bcrypt](https://pypi.org/project/bcrypt/)
- [SQLite](https://www.sqlite.org/)
- [pytest](https://docs.pytest.org/)
- [Groq API](https://console.groq.com/docs/)

### Generative AI Declaration

ChatGPT was used to assist with code generation, debugging, code explanations, testing, application improvements and the structure and wording of the README documentation.
