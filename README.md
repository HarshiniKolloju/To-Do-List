# 🎯 SmartTodo: Production-Ready Task Suite

SmartTodo is a modular, secure, and production-ready Python Streamlit Todo List application featuring secure bcrypt authentication, thread-safe JSON database storage with atomic operations, and interactive data analytics.

## 🌟 Key Features

* **Secure Authentication**: Register and login pages featuring password hashing with bcrypt, session persistence, input validation, and password strength checks.
* **Modern UI Layout**: Styled with custom CSS, glassmorphism design, custom page headers, visual cards, loading animations, and dynamic priority badges.
* **Full CRUD Task Manager**:
  * Add, edit, delete, and toggle tasks.
  * Search, sort (by date/priority/creation), and filter (by status/category/priority) tasks.
  * Input validations (prevent duplicate tasks, validate date bounds).
* **Detailed Analytics Panel**: Interactive data metrics and charts using Pandas and Plotly (Completion Rates, Priority Allocations, Category spreads, and Task Creation trends).
* **Activity Audit History**: Log of security events (logins, registration, logouts) and task updates. Features CSV & JSON history reports download options.
* **Profile Settings**: Reset passwords, change registered email, or perform safe account deletions.
* **System Controls**: Backup full JSON databases, restore backups, switch themes, and factory reset files.
* **Atomic JSON Storage**: No database installations required. Utilizes process locks (`threading.Lock`) and atomic temporary swaps (`os.replace`) to prevent database corruption.

---

## 📂 Project Structure

```
SmartTodo/
│
├── app.py                     # Entry point & navigation routing
├── requirements.txt           # Main python dependency declarations
├── packages.txt               # System package specifications
├── runtime.txt                # Python runtime target spec
├── .env.example               # Template environment configuration
├── README.md                  # App documentation
│
├── assets/
│   ├── logo.png               # App branding logo
│   └── style.css              # Custom layout override stylesheet
│
├── config/
│   ├── config.py              # Logging setup, folder boot initialization
│   └── constants.py           # Priority mappings, theme constants
│
├── database/
│   ├── users.json             # Encoded user profiles database
│   ├── tasks.json             # Core tasks items store
│   └── history.json           # User audit logs tracker
│
├── modules/
│   ├── auth.py                # BCrypt encryption & auth forms
│   ├── json_database.py       # Thread-safe database retrieval layer
│   ├── task_manager.py        # Task validation controllers
│   ├── history_manager.py     # History logger operations
│   └── dashboard.py           # Dashboard widgets (optional helper)
│   ├── analytics.py           # Analytics charts (optional helper)
│   └── utilities.py           # UI components helper (optional helper)
│
└── utils/
    ├── helpers.py             # Math counters, greeting tools
    ├── validators.py          # Email regex, pwd complexity, dates
    └── styles.py              # CSS injectors & HTML badge utilities
```

---

## 🚀 Installation & Local Development

### 1. Prerequisite
Ensure you have **Python 3.11** or higher installed.

### 2. Set Up Virtual Environment
Create a clean environment locally in the project root:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment File
Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

### 5. Running the Application
Launch the Streamlit server:
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## ☁️ Production Deployment

SmartTodo can be deployed directly to cloud platforms without modifications.

### Streamlit Community Cloud
1. Push your repository code to GitHub.
2. Log in to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Connect your repository, specify `app.py` as the entry file, and launch.

### Render / Railway
1. Both platforms auto-detect the Python runtime via `runtime.txt` and python packages from `requirements.txt`.
2. Set the start command to:
   ```bash
   streamlit run app.py --server.port $PORT
   ```

---

## 🔮 Future Enhancements
* Subtask checklist inside core tasks.
* Email notifications for overdue items.
* Recurring task scheduler templates.

## 📄 License
This project is licensed under the MIT License.
